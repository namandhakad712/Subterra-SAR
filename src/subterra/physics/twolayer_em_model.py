"""Analytical two-layer electromagnetic radiative-transfer and thermal-noise (NESZ)
forward/inverse model for spaceborne L-band (1.2575 GHz) subsurface radar imaging.

Physical foundations (all verified primary literature):
- Two-layer desert subsurface radar backscatter & Fresnel refraction:
  Schaber et al. (1986), IEEE TGRS GE-24(4):603-623, doi:10.1109/tgrs.1986.289677;
  Farr et al. (1986), IEEE TGRS GE-24(4):590-594, doi:10.1109/tgrs.1986.289675;
  Paillou et al. (2003), IEEE TGRS 41(7):1672-1684, doi:10.1109/tgrs.2003.813275.
- Dry quartz sand microwave permittivity:
  Mätzler (1998), IEEE TGRS 36(1):317-319, doi:10.1109/36.655342.
- Wet sandy soil microwave dielectric mixing:
  Hallikainen et al. (1985), IEEE TGRS GE-23(1):25-34, doi:10.1109/tgrs.1985.289497;
  Dobson et al. (1985), IEEE TGRS GE-23(1):35-46, doi:10.1109/tgrs.1985.289498.
- Rough-surface bare-soil radar scattering (IEM / SPM / Oh polarimetric model):
  Fung, Li & Chen (1992), IEEE TGRS 30(2):356-369, doi:10.1109/36.134085;
  Oh, Sarabandi & Ulaby (1992), IEEE TGRS 30(2):370-381, doi:10.1109/36.134086.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Literal

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize_scalar

C_LIGHT_M_S: float = 299_792_458.0
NISAR_L_FREQ_GHZ: float = 1.2575
NISAR_L_WAVELENGTH_M: float = C_LIGHT_M_S / (NISAR_L_FREQ_GHZ * 1.0e9)
EPS_0_F_M: float = 8.854_187_8128e-12

PolType = Literal["HH", "VV", "HV", "VH"]


def db_to_linear(db: float | np.ndarray) -> float | np.ndarray:
    """Convert decibels (10 log10 scale) to linear power ratio."""
    arr = np.asarray(db, dtype=np.float64)
    out = np.power(10.0, arr / 10.0)
    return float(out) if np.ndim(db) == 0 else out


def linear_to_db(lin: float | np.ndarray, floor: float = 1e-12) -> float | np.ndarray:
    """Convert linear power ratio to decibels with strict positivity floor."""
    arr = np.asarray(lin, dtype=np.float64)
    out = 10.0 * np.log10(np.maximum(arr, floor))
    return float(out) if np.ndim(lin) == 0 else out


@dataclass(frozen=True)
class TwoLayerEMParams:
    """Physical parameters for a dry-to-damp quartz sand sheet over a rough substrate."""

    theta_i_deg: float = 37.0
    eps_real: float = 2.80
    loss_tangent: float = 0.004
    sand_thickness_m: float = 0.50
    sigma_surf_db: float = -28.0
    sigma_sub_db: float = -15.5
    nesz_h5_db: float = -33.7
    freq_ghz: float = NISAR_L_FREQ_GHZ
    pol: PolType = "HH"


@dataclass(frozen=True)
class NESZValidationResult:
    """Zero-free-parameter validation summary for one NISAR mode/orbit observation."""

    target_id: str
    mode_label: str
    pol: str
    bandwidth_mhz: float
    inc_deg: float
    official_h5_nesz_db: float
    scene_med_obs_db: float
    inferred_bg_true_db: float
    nesz_headroom_db: float
    c_true_dark_tail_db: float
    c_obs_dark_tail_db: float
    c_pred_dark_tail_db: float
    c_err_db: float
    sigma_obs_dark_tail_db: float
    sigma_pred_dark_tail_db: float
    sigma_err_db: float
    deming_obs: float
    deming_pred: float
    deming_err: float
    local_slope_at_bg: float
    local_slope_at_dark_tail: float


@dataclass(frozen=True)
class DetectabilityPoint:
    """Operating point on the unified NISAR subsurface detectability phase diagram."""

    label: str
    region: str
    mode: str
    nesz_headroom_db: float
    tau_optical_depth: float
    coherence_12d: float
    c_obs_pred_db: float
    snr_bg_db: float
    detectable_predicted: bool
    verified_observed: bool


@dataclass(frozen=True)
class DielectricInversionResult:
    """Per-reach, per-epoch inverted optical depth and dielectric moisture perturbation."""

    target_id: str
    candidate_id: str
    region: str
    epoch: int
    linci_deg: float
    delta_int_hh_db: float
    delta_int_hv_db: float
    delta_core_hh_db: float
    delta_core_hv_db: float
    delta_hv_minus_hh_db: float
    delta_tau_mle: float
    delta_tau_ci95_lo: float
    delta_tau_ci95_hi: float
    h1_pred_hh_db: float
    h1_pred_hv_db: float
    h1_pred_hv_minus_hh_db: float
    h2a_spm_pred_hv_db: float
    h2a_spm_pred_hv_minus_hh_db: float
    h2b_oh92_pred_hv_db: float
    h2b_oh92_pred_hv_minus_hh_db: float
    delta_eps_imag_h040m: float
    delta_mv_dobson_h040m_pct: float
    delta_mv_dobson_lo_h060m_pct: float
    delta_mv_dobson_hi_h020m_pct: float
    delta_mv_hallikainen_h040m_pct: float
    effective_sigma_s_m_h040m: float


@dataclass(frozen=True)
class ModelComparisonResult:
    """Formal AIC/BIC/RMSE comparison between H1 (dielectric) and H2 (roughness smoothing)."""

    model_name: str
    hypothesis_code: str
    n_obs: int
    n_params: int
    rmse_hh_db: float
    rmse_hv_db: float
    rmse_hv_minus_hh_db: float
    rmse_joint_db: float
    mean_bias_hv_minus_hh_db: float
    log_likelihood: float
    aic: float
    aicc: float
    bic: float
    delta_aic: float
    delta_bic: float


# ==============================================================================
# 1. TWO-LAYER ELECTROMAGNETIC PROPAGATION & BACKSCATTER FORWARD MODEL
# ==============================================================================
def snell_refraction_angle_rad(theta_i_deg: float | np.ndarray, eps_real: float) -> float | np.ndarray:
    """Snell refraction angle theta_t (radians) from air into a low-loss dielectric (eps_real >= 1)."""
    if eps_real < 1.0:
        raise ValueError(f"Relative permittivity eps_real must be >= 1.0, got {eps_real}")
    ti = np.deg2rad(np.asarray(theta_i_deg, dtype=np.float64))
    sin_tt = np.clip(np.sin(ti) / math.sqrt(eps_real), -1.0, 1.0)
    tt = np.arcsin(sin_tt)
    return float(tt) if np.ndim(theta_i_deg) == 0 else tt


def fresnel_reflection_coeff(
    theta_i_deg: float | np.ndarray,
    eps_complex: complex | float,
    pol: Literal["H", "V", "HH", "VV"] = "HH",
) -> complex | np.ndarray:
    """Exact complex Fresnel reflection amplitude R_H or R_V at an air-sand interface.

    Convention: eps_complex = eps' - 1j * eps'' (eps'' >= 0 for passive lossy media).
    """
    ti = np.deg2rad(np.asarray(theta_i_deg, dtype=np.float64))
    cos_i = np.cos(ti)
    sin2_i = np.sin(ti) ** 2
    eps = complex(eps_complex)
    # Choose physical branch with Re(sqrt) >= 0 and Im(sqrt) <= 0
    root = np.sqrt(eps - sin2_i)
    if np.ndim(root) == 0:
        if root.real < 0:
            root = -root
    else:
        root = np.where(root.real < 0, -root, root)
    p = pol.upper()
    if p in ("H", "HH"):
        r = (cos_i - root) / (cos_i + root)
    elif p in ("V", "VV"):
        r = (eps * cos_i - root) / (eps * cos_i + root)
    else:
        raise ValueError(f"Unsupported Fresnel reflection polarization: {pol}")
    return complex(r) if np.ndim(theta_i_deg) == 0 else r


def fresnel_two_way_power_transmissivity(
    theta_i_deg: float | np.ndarray,
    eps_complex: complex | float,
    pol: PolType = "HH",
) -> float | np.ndarray:
    """Two-way Fresnel power transmissivity T_pp^2(theta_i, eps) across air->sand->air.

    For co-pol: T_HH^2 = (1 - |R_H|^2)^2, T_VV^2 = (1 - |R_V|^2)^2.
    For cross-pol by reciprocity: T_HV^2 = T_VH^2 = (1 - |R_H|^2) * (1 - |R_V|^2).
    """
    p = pol.upper()
    if p == "HH":
        rh = fresnel_reflection_coeff(theta_i_deg, eps_complex, "H")
        t1 = 1.0 - np.abs(rh) ** 2
        t2 = t1 * t1
    elif p == "VV":
        rv = fresnel_reflection_coeff(theta_i_deg, eps_complex, "V")
        t1 = 1.0 - np.abs(rv) ** 2
        t2 = t1 * t1
    elif p in ("HV", "VH"):
        rh = fresnel_reflection_coeff(theta_i_deg, eps_complex, "H")
        rv = fresnel_reflection_coeff(theta_i_deg, eps_complex, "V")
        t2 = (1.0 - np.abs(rh) ** 2) * (1.0 - np.abs(rv) ** 2)
    else:
        raise ValueError(f"Unsupported polarization: {pol}")
    return float(t2) if np.ndim(theta_i_deg) == 0 else t2


def attenuation_constant_np_m(
    eps_real: float,
    loss_tangent: float | None = None,
    eps_imag: float | None = None,
    freq_ghz: float = NISAR_L_FREQ_GHZ,
) -> tuple[float, float, float]:
    """Return (alpha_field_np_m, kappa_e_power_np_m, penetration_depth_m).

    Exact plane-wave propagation constant in lossy non-magnetic medium:
      alpha = (2*pi/lambda_0) * sqrt((eps'/2) * (sqrt(1 + tan^2(delta)) - 1))
      kappa_e = 2 * alpha  (one-way power extinction coefficient, Np/m)
      delta_p = 1 / kappa_e  (1/e one-way power penetration depth, m)
    """
    if eps_real < 1.0:
        raise ValueError(f"eps_real must be >= 1.0, got {eps_real}")
    if eps_imag is None:
        if loss_tangent is None:
            raise ValueError("Provide either loss_tangent or eps_imag")
        tan_d = float(loss_tangent)
    else:
        tan_d = float(eps_imag) / float(eps_real)
    if tan_d < 0.0:
        raise ValueError(f"Loss tangent must be >= 0, got {tan_d}")
    lam0 = C_LIGHT_M_S / (freq_ghz * 1.0e9)
    alpha = (2.0 * math.pi / lam0) * math.sqrt(0.5 * eps_real * (math.sqrt(1.0 + tan_d * tan_d) - 1.0))
    kappa_e = 2.0 * alpha
    delta_p = (1.0 / kappa_e) if kappa_e > 0.0 else float("inf")
    return alpha, kappa_e, delta_p


def twolayer_backscatter_linear(
    theta_i_deg: float | np.ndarray,
    eps_real: float,
    tau_optical_depth: float | np.ndarray,
    sigma_surf_db: float,
    sigma_sub_db: float,
    nesz_h5_db: float = -999.0,
    loss_tangent: float = 0.004,
    pol: PolType = "HH",
) -> float | np.ndarray:
    """Two-layer desert SAR observed linear backscatter power:
      sigma0_obs = sigma0_surf + T_pp^2(theta_i) * sigma0_sub * exp(-2 * tau / cos(theta_t)) + NESZ_H5
    """
    eps_c = complex(eps_real, -eps_real * loss_tangent)
    theta_t = snell_refraction_angle_rad(theta_i_deg, eps_real)
    cos_t = np.cos(theta_t)
    t_two_way = fresnel_two_way_power_transmissivity(theta_i_deg, eps_c, pol=pol)
    upsilon_sq = np.exp(-2.0 * np.asarray(tau_optical_depth, dtype=np.float64) / cos_t)
    sig_surf = db_to_linear(sigma_surf_db)
    sig_sub = db_to_linear(sigma_sub_db)
    nesz_lin = db_to_linear(nesz_h5_db) if nesz_h5_db > -200.0 else 0.0
    total = sig_surf + t_two_way * sig_sub * upsilon_sq + nesz_lin
    if np.ndim(theta_i_deg) == 0 and np.ndim(tau_optical_depth) == 0:
        return float(total)
    return total


def twolayer_backscatter_db(
    theta_i_deg: float | np.ndarray,
    eps_real: float,
    tau_optical_depth: float | np.ndarray,
    sigma_surf_db: float,
    sigma_sub_db: float,
    nesz_h5_db: float = -999.0,
    loss_tangent: float = 0.004,
    pol: PolType = "HH",
) -> float | np.ndarray:
    """Two-layer desert SAR observed backscatter in dB."""
    lin = twolayer_backscatter_linear(
        theta_i_deg=theta_i_deg,
        eps_real=eps_real,
        tau_optical_depth=tau_optical_depth,
        sigma_surf_db=sigma_surf_db,
        sigma_sub_db=sigma_sub_db,
        nesz_h5_db=nesz_h5_db,
        loss_tangent=loss_tangent,
        pol=pol,
    )
    return linear_to_db(lin)


# ==============================================================================
# 2. CLOSED-FORM NESZ CONTRAST-COMPRESSION LAW
# ==============================================================================
def noise_free_bg_from_obs_db(
    sigma_bg_obs_db: float | np.ndarray,
    nesz_h5_db: float | np.ndarray,
    min_snr_linear: float = 1e-3,
) -> float | np.ndarray:
    """Invert noise-free background backscatter sigma0_bg_true = sigma0_bg_obs - NESZ_H5 (linear)."""
    obs_lin = np.asarray(db_to_linear(sigma_bg_obs_db), dtype=np.float64)
    n_lin = np.asarray(db_to_linear(nesz_h5_db), dtype=np.float64)
    sig_true_lin = np.maximum(obs_lin - n_lin, n_lin * min_snr_linear)
    out = linear_to_db(sig_true_lin)
    if np.ndim(sigma_bg_obs_db) == 0 and np.ndim(nesz_h5_db) == 0:
        return float(out)
    return out


def observed_contrast_db(
    c_true_db: float | np.ndarray,
    sigma_bg_true_db: float | np.ndarray,
    nesz_h5_db: float | np.ndarray,
) -> float | np.ndarray:
    """Exact closed-form NESZ-compressed backscatter contrast in dB:
      C_obs = 10 log10( (10^(C_true/10) + eta_bg) / (1 + eta_bg) ),
    where eta_bg = NESZ_H5 / sigma0_bg_true = 10^((NESZ_H5_dB - sigma0_bg_true_dB)/10).
    """
    c_lin = np.power(10.0, np.asarray(c_true_db, dtype=np.float64) / 10.0)
    eta_bg = np.power(10.0, (np.asarray(nesz_h5_db, dtype=np.float64) - np.asarray(sigma_bg_true_db, dtype=np.float64)) / 10.0)
    c_obs = 10.0 * np.log10((c_lin + eta_bg) / (1.0 + eta_bg))
    if np.ndim(c_true_db) == 0 and np.ndim(sigma_bg_true_db) == 0 and np.ndim(nesz_h5_db) == 0:
        return float(c_obs)
    return c_obs


def contrast_compression_slope_local(
    c_true_db: float | np.ndarray,
    sigma_bg_true_db: float | np.ndarray,
    nesz_h5_db: float | np.ndarray,
) -> float | np.ndarray:
    """Exact analytical local contrast-compression slope:
      S_pred = dC_NISAR / dC_true = 10^(C_true/10) / (10^(C_true/10) + eta_bg)
             = SNR_px / (1 + SNR_px).
    """
    c_lin = np.power(10.0, np.asarray(c_true_db, dtype=np.float64) / 10.0)
    eta_bg = np.power(10.0, (np.asarray(nesz_h5_db, dtype=np.float64) - np.asarray(sigma_bg_true_db, dtype=np.float64)) / 10.0)
    slope = c_lin / (c_lin + eta_bg)
    if np.ndim(c_true_db) == 0 and np.ndim(sigma_bg_true_db) == 0 and np.ndim(nesz_h5_db) == 0:
        return float(slope)
    return slope


def contrast_compression_secant(
    c_true_db: float | np.ndarray,
    sigma_bg_true_db: float | np.ndarray,
    nesz_h5_db: float | np.ndarray,
) -> float | np.ndarray:
    """Secant compression ratio C_obs(C_true) / C_true (reduces to local slope at C_true -> 0)."""
    c_arr = np.asarray(c_true_db, dtype=np.float64)
    c_obs = np.asarray(observed_contrast_db(c_arr, sigma_bg_true_db, nesz_h5_db), dtype=np.float64)
    loc = np.asarray(contrast_compression_slope_local(0.0, sigma_bg_true_db, nesz_h5_db), dtype=np.float64)
    sec = np.where(np.abs(c_arr) < 1e-6, loc, c_obs / np.where(np.abs(c_arr) < 1e-6, 1.0, c_arr))
    if np.ndim(c_true_db) == 0 and np.ndim(sigma_bg_true_db) == 0 and np.ndim(nesz_h5_db) == 0:
        return float(sec)
    return sec


def deming_slope(x: np.ndarray, y: np.ndarray, delta: float = 1.0) -> float:
    """Orthogonal / Deming regression slope (variance ratio delta = sigma_yy / sigma_xx)."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    fin = np.isfinite(x) & np.isfinite(y)
    x, y = x[fin], y[fin]
    if x.size < 3:
        return float("nan")
    xm = x - np.mean(x)
    ym = y - np.mean(y)
    sxx = float(np.mean(xm * xm))
    syy = float(np.mean(ym * ym))
    sxy = float(np.mean(xm * ym))
    if abs(sxy) < 1e-12:
        return 0.0
    return float((syy - delta * sxx + math.sqrt((syy - delta * sxx) ** 2 + 4.0 * delta * sxy * sxy)) / (2.0 * sxy))


def predict_population_deming_slope(
    c_true_samples_db: np.ndarray,
    sigma_bg_true_db: float,
    nesz_h5_db: float,
    delta: float = 1.0,
) -> dict[str, float]:
    """Propagate a distribution of true noise-free contrasts through the exact NESZ law (0 free params)."""
    x = np.asarray(c_true_samples_db, dtype=np.float64)
    x = x[np.isfinite(x)]
    y = np.asarray(observed_contrast_db(x, sigma_bg_true_db, nesz_h5_db), dtype=np.float64)
    s_dem = deming_slope(x, y, delta=delta)
    xm, ym = x - x.mean(), y - y.mean()
    s_ols = float(np.sum(xm * ym) / max(np.sum(xm * xm), 1e-12))
    r = float(np.corrcoef(x, y)[0, 1]) if x.size > 2 else float("nan")
    return {
        "deming_slope_pred": s_dem,
        "ols_slope_pred": s_ols,
        "r_pred": r,
        "local_slope_bg": float(contrast_compression_slope_local(0.0, sigma_bg_true_db, nesz_h5_db)),
        "local_slope_m5db": float(contrast_compression_slope_local(-5.0, sigma_bg_true_db, nesz_h5_db)),
    }


def predict_mode_compression_summary(
    sigma_bg_true_db: float,
    nesz_h5_db: float,
    c_true_channel_db: float = -5.0,
    c_true_samples_db: np.ndarray | None = None,
) -> dict[str, float | bool]:
    """A priori mode feasibility & compression prediction from background sigma0 and official HDF5 NESZ."""
    headroom_db = float(sigma_bg_true_db - nesz_h5_db)
    c_obs_ch = float(observed_contrast_db(c_true_channel_db, sigma_bg_true_db, nesz_h5_db))
    s_bg = float(contrast_compression_slope_local(0.0, sigma_bg_true_db, nesz_h5_db))
    s_ch = float(contrast_compression_slope_local(c_true_channel_db, sigma_bg_true_db, nesz_h5_db))
    s_sec = float(contrast_compression_secant(c_true_channel_db, sigma_bg_true_db, nesz_h5_db))
    if c_true_samples_db is not None:
        pop = predict_population_deming_slope(c_true_samples_db, sigma_bg_true_db, nesz_h5_db)
        s_dem = pop["deming_slope_pred"]
    else:
        # Standard zero-mean desert contrast distribution (sigma = 2.5 dB, slightly left-skewed)
        grid = np.linspace(-7.5, 5.5, 401)
        weights = np.exp(-0.5 * (grid / 2.6) ** 2)
        y = np.asarray(observed_contrast_db(grid, sigma_bg_true_db, nesz_h5_db), dtype=np.float64)
        w = weights / np.sum(weights)
        mx, my = float(np.sum(w * grid)), float(np.sum(w * y))
        sxx = float(np.sum(w * (grid - mx) ** 2))
        syy = float(np.sum(w * (y - my) ** 2))
        sxy = float(np.sum(w * (grid - mx) * (y - my)))
        s_dem = float((syy - sxx + math.sqrt((syy - sxx) ** 2 + 4.0 * sxy * sxy)) / (2.0 * sxy))
    sig_obs_bg = float(linear_to_db(db_to_linear(sigma_bg_true_db) + db_to_linear(nesz_h5_db)))
    sig_obs_ch = float(linear_to_db(db_to_linear(sigma_bg_true_db + c_true_channel_db) + db_to_linear(nesz_h5_db)))
    return {
        "sigma_bg_true_db": float(sigma_bg_true_db),
        "nesz_h5_db": float(nesz_h5_db),
        "nesz_headroom_db": headroom_db,
        "sigma_bg_obs_pred_db": sig_obs_bg,
        "sigma_channel_obs_pred_db": sig_obs_ch,
        "c_obs_channel_pred_db": c_obs_ch,
        "local_slope_bg": s_bg,
        "local_slope_channel": s_ch,
        "secant_compression": s_sec,
        "deming_slope_pred": s_dem,
        "passes_3p5db_gate_a_priori": bool(abs(c_obs_ch) >= 3.5 and headroom_db >= 3.0),
    }


def validate_nesz_compression_against_benchmark(
    records: Iterable[dict],
    c_true_samples_by_target: dict[str, np.ndarray] | None = None,
) -> tuple[list[NESZValidationResult], dict[str, float]]:
    """Zero-free-parameter validation of the closed-form NESZ law against empirical multi-mode SAR scenes.

    Each record must contain:
      target_id, mode_label, pol, bandwidth_mhz, inc_deg, official_h5_nesz_db,
      scene_med_obs_db, c_true_dark_tail_db, c_obs_dark_tail_db,
      sigma_obs_dark_tail_db, deming_obs.
    """
    results: list[NESZValidationResult] = []
    c_errs, sig_errs, sl_errs = [], [], []
    for rec in records:
        tid = str(rec["target_id"])
        nesz = float(rec["official_h5_nesz_db"])
        bg_obs = float(rec["scene_med_obs_db"])
        bg_true = float(noise_free_bg_from_obs_db(bg_obs, nesz))
        c_true = float(rec["c_true_dark_tail_db"])
        c_obs = float(rec["c_obs_dark_tail_db"])
        sig_obs = float(rec["sigma_obs_dark_tail_db"])
        dem_obs = float(rec["deming_obs"])

        c_pred = float(observed_contrast_db(c_true, bg_true, nesz))
        sig_pred = float(linear_to_db(db_to_linear(bg_true + c_true) + db_to_linear(nesz)))
        samples = c_true_samples_by_target.get(tid) if c_true_samples_by_target else None
        pred_sum = predict_mode_compression_summary(bg_true, nesz, c_true, c_true_samples_db=samples)
        dem_pred = float(pred_sum["deming_slope_pred"])

        c_err = c_pred - c_obs
        sig_err = sig_pred - sig_obs
        dem_err = dem_pred - dem_obs
        c_errs.append(c_err)
        sig_errs.append(sig_err)
        sl_errs.append(dem_err)

        results.append(
            NESZValidationResult(
                target_id=tid,
                mode_label=str(rec["mode_label"]),
                pol=str(rec["pol"]),
                bandwidth_mhz=float(rec["bandwidth_mhz"]),
                inc_deg=float(rec["inc_deg"]),
                official_h5_nesz_db=nesz,
                scene_med_obs_db=bg_obs,
                inferred_bg_true_db=bg_true,
                nesz_headroom_db=bg_true - nesz,
                c_true_dark_tail_db=c_true,
                c_obs_dark_tail_db=c_obs,
                c_pred_dark_tail_db=c_pred,
                c_err_db=c_err,
                sigma_obs_dark_tail_db=sig_obs,
                sigma_pred_dark_tail_db=sig_pred,
                sigma_err_db=sig_err,
                deming_obs=dem_obs,
                deming_pred=dem_pred,
                deming_err=dem_err,
                local_slope_at_bg=float(pred_sum["local_slope_bg"]),
                local_slope_at_dark_tail=float(pred_sum["local_slope_channel"]),
            )
        )

    c_arr = np.asarray(c_errs, dtype=np.float64)
    s_arr = np.asarray(sig_errs, dtype=np.float64)
    d_arr = np.asarray(sl_errs, dtype=np.float64)
    metrics = {
        "n_modes": len(results),
        "contrast_rmse_db": float(np.sqrt(np.mean(c_arr ** 2))) if c_arr.size else float("nan"),
        "contrast_mae_db": float(np.mean(np.abs(c_arr))) if c_arr.size else float("nan"),
        "dark_tail_sigma0_rmse_db": float(np.sqrt(np.mean(s_arr ** 2))) if s_arr.size else float("nan"),
        "deming_slope_rmse": float(np.sqrt(np.mean(d_arr ** 2))) if d_arr.size else float("nan"),
        "deming_slope_mae": float(np.mean(np.abs(d_arr))) if d_arr.size else float("nan"),
    }
    return results, metrics


# ==============================================================================
# 3. UNIFIED NISAR SUBSURFACE DETECTABILITY PHASE DIAGRAM
# ==============================================================================
def evaluate_detectability_phase_grid(
    headroom_db_grid: np.ndarray,
    tau_grid: np.ndarray,
    theta_i_deg: float = 37.0,
    eps_real: float = 2.80,
    loss_tangent: float = 0.004,
    sigma_surf_db: float = -27.5,
    sigma_sub_db: float = -16.0,
    tau_channel_deep: float = 3.5,
    pol: PolType = "HH",
    c_thresh_db: float = 3.5,
    snr_thresh_db: float = 3.0,
) -> dict[str, np.ndarray]:
    """Evaluate exact two-layer + NESZ detectability contours over (headroom_dB, tau_interfluve).

    At each (headroom_dB, tau_interfluve):
      - Interfluve (background) noise-free backscatter:
          sigma_bg_true(tau) = sigma_surf + T^2 * sigma_sub * exp(-2 * tau / cos(theta_t))
      - Deep sand-filled paleochannel core (tau_ch >> 1):
          sigma_ch_true = sigma_surf + T^2 * sigma_sub * exp(-2 * tau_ch / cos(theta_t))
      - True contrast: C_true(tau) = 10 log10(sigma_ch_true / sigma_bg_true(tau)) <= 0
      - Thermal noise level at given headroom: NESZ_H5 = sigma_bg_true(tau) - headroom_dB
      - Observed contrast: C_obs = observed_contrast_db(C_true, sigma_bg_true, NESZ_H5)
      - Detectable when |C_obs| >= c_thresh_db AND headroom_dB >= snr_thresh_db.
    """
    H_mesh, T_mesh = np.meshgrid(headroom_db_grid, tau_grid)
    bg_true_db = twolayer_backscatter_db(
        theta_i_deg=theta_i_deg,
        eps_real=eps_real,
        tau_optical_depth=T_mesh,
        sigma_surf_db=sigma_surf_db,
        sigma_sub_db=sigma_sub_db,
        nesz_h5_db=-999.0,
        loss_tangent=loss_tangent,
        pol=pol,
    )
    ch_true_db = float(
        twolayer_backscatter_db(
            theta_i_deg=theta_i_deg,
            eps_real=eps_real,
            tau_optical_depth=tau_channel_deep,
            sigma_surf_db=sigma_surf_db,
            sigma_sub_db=sigma_sub_db,
            nesz_h5_db=-999.0,
            loss_tangent=loss_tangent,
            pol=pol,
        )
    )
    c_true_db = ch_true_db - bg_true_db
    nesz_db = bg_true_db - H_mesh
    c_obs_db = np.asarray(observed_contrast_db(c_true_db, bg_true_db, nesz_db), dtype=np.float64)
    detectable = (np.abs(c_obs_db) >= c_thresh_db) & (H_mesh >= snr_thresh_db)
    return {
        "headroom_db": H_mesh,
        "tau": T_mesh,
        "bg_true_db": bg_true_db,
        "c_true_db": c_true_db,
        "c_obs_db": c_obs_db,
        "abs_c_obs_db": np.abs(c_obs_db),
        "detectable": detectable,
    }


# ==============================================================================
# 4. QUARTZ SAND DIELECTRIC MIXING MODELS AT 1.2575 GHz (WORKSTREAM 2)
# ==============================================================================
def matzler_dry_sand_permittivity(
    bulk_density_g_cm3: float = 1.60,
    quartz_eps_real: float = 4.50,
    loss_tangent_dry: float = 0.004,
) -> complex:
    """Dry quartz sand permittivity following Mätzler (1998, IEEE TGRS 36:317-319)
    via refractive-index (Lichtenecker/CRIM) packing of solid quartz (rho_s = 2.65 g/cm^3).
    For rho_b = 1.60 g/cm^3 and eps_quartz = 4.5, yields eps' = 2.81, matching Sahara/Arabian dry sand.
    """
    rho_s = 2.65
    v_s = np.clip(bulk_density_g_cm3 / rho_s, 0.0, 1.0)
    # CRIM / refractive mixing: sqrt(eps') = (1 - v_s)*1 + v_s*sqrt(eps_q)
    eps_r = ((1.0 - v_s) + v_s * math.sqrt(quartz_eps_real)) ** 2
    eps_i = eps_r * loss_tangent_dry
    return complex(eps_r, -eps_i)


def _debye_free_water_permittivity(
    freq_ghz: float = NISAR_L_FREQ_GHZ,
    temp_c: float = 25.0,
    sigma_eff_s_m: float = 0.0,
) -> complex:
    """Debye complex permittivity of liquid water at frequency f (GHz) and temperature T (C),
    plus ionic conductivity loss term sigma_eff / (2*pi*f*eps_0).
    """
    f_hz = freq_ghz * 1.0e9
    eps_winf = 4.9
    # Klein & Swift (1977) / Ulaby standard static dielectric constant & relaxation time
    eps_w0 = 88.045 - 0.4147 * temp_c + 6.295e-4 * (temp_c ** 2) + 1.075e-5 * (temp_c ** 3)
    tau_w = (1.1109e-10 - 3.824e-12 * temp_c + 6.938e-14 * (temp_c ** 2) - 5.096e-16 * (temp_c ** 3)) / (2.0 * math.pi)
    wt = 2.0 * math.pi * f_hz * tau_w
    eps_r = eps_winf + (eps_w0 - eps_winf) / (1.0 + wt * wt)
    eps_i_dip = (eps_w0 - eps_winf) * wt / (1.0 + wt * wt)
    eps_i_cond = sigma_eff_s_m / (2.0 * math.pi * f_hz * EPS_0_F_M)
    return complex(eps_r, -(eps_i_dip + eps_i_cond))


def dobson_sand_permittivity(
    mv: float,
    sand_frac: float = 0.92,
    clay_frac: float = 0.03,
    bulk_density_g_cm3: float = 1.60,
    freq_ghz: float = NISAR_L_FREQ_GHZ,
    temp_c: float = 25.0,
    saline_sigma_extra_s_m: float = 0.0,
    dry_loss_tangent: float = 0.004,
) -> complex:
    """Dobson et al. (1985, IEEE TGRS GE-23:35-46) semi-empirical four-component dielectric
    mixing model for hyper-arid quartz sand at L-band (1.2575 GHz), anchored continuously to
    Mätzler (1998) dry sand baseline at mv = 0.

    Returns eps = eps' - j * eps'' (passive lossy convention, eps'' >= 0).
    """
    mv = max(float(mv), 0.0)
    rho_b = float(bulk_density_g_cm3)
    rho_s = 2.65
    alpha_shape = 0.65
    # Dobson et al. (1985) Eq. (27)-(29)
    eps_s = (1.01 + 0.44 * rho_s) ** 2 - 0.062
    beta_p = 1.2748 - 0.519 * sand_frac - 0.152 * clay_frac
    beta_pp = 1.33797 - 0.603 * sand_frac - 0.166 * clay_frac
    # Dobson et al. (1985) Eq. (30) effective conductivity for 1.4 GHz (S/m)
    sigma_eff = max(-1.645 + 1.939 * rho_b - 2.25622 * sand_frac + 1.594 * clay_frac, 0.01)
    # In hyper-arid desert sand (low clay), bulk ionic conductivity is added when saline crust dissolves
    sigma_total = sigma_eff + float(saline_sigma_extra_s_m)
    eps_fw = _debye_free_water_permittivity(freq_ghz=freq_ghz, temp_c=temp_c, sigma_eff_s_m=sigma_total)
    eps_dry = matzler_dry_sand_permittivity(bulk_density_g_cm3=rho_b, loss_tangent_dry=dry_loss_tangent)

    # Real part (Dobson Eq. 26)
    eps_r_dobson = (1.0 + (rho_b / rho_s) * (eps_s ** alpha_shape - 1.0) + (mv ** beta_p) * (eps_fw.real ** alpha_shape) - mv) ** (1.0 / alpha_shape)
    # Anchor exact dry offset so mv=0 smoothly matches Mätzler dry sand
    eps_r_dry_dobson = (1.0 + (rho_b / rho_s) * (eps_s ** alpha_shape - 1.0)) ** (1.0 / alpha_shape)
    eps_r = eps_dry.real + (eps_r_dobson - eps_r_dry_dobson)

    # Imaginary part: dry quartz loss + Dobson wet pore-water loss
    eps_i_wet = ((mv ** beta_pp) * (abs(eps_fw.imag) ** alpha_shape)) ** (1.0 / alpha_shape) if mv > 0.0 else 0.0
    eps_i = abs(eps_dry.imag) + eps_i_wet
    return complex(float(eps_r), -float(eps_i))


def hallikainen_sand_permittivity(
    mv: float,
    sand_frac: float = 0.92,
    clay_frac: float = 0.03,
    freq_ghz: float = NISAR_L_FREQ_GHZ,
    dry_loss_tangent: float = 0.004,
) -> complex:
    """Hallikainen et al. (1985, IEEE TGRS GE-23:25-34) Table II 1.4 GHz empirical polynomial
    for sandy soil, frequency-scaled to 1.2575 GHz via the Debye free-water loss ratio and
    anchored continuously at mv = 0 to Mätzler (1998) dry quartz sand.
    """
    mv = max(float(mv), 0.0)
    S = sand_frac * 100.0
    C = clay_frac * 100.0
    # Hallikainen et al. (1985) Table II coefficients at 1.4 GHz (S, C in percent)
    a0_r, a1_r, a2_r = 2.862, -0.012, 0.001
    b0_r, b1_r, b2_r = 3.803, 0.462, -0.341
    c0_r, c1_r, c2_r = 119.006, -0.500, 0.633

    a0_i, a1_i, a2_i = 0.356, -0.003, -0.008
    b0_i, b1_i, b2_i = 5.507, 0.044, -0.002
    c0_i, c1_i, c2_i = 17.753, -0.313, 0.206

    a_r = a0_r + a1_r * S + a2_r * C
    b_r = b0_r + b1_r * S + b2_r * C
    c_r = c0_r + c1_r * S + c2_r * C

    b_i = b0_i + b1_i * S + b2_i * C
    c_i = c0_i + c1_i * S + c2_i * C

    eps_dry = matzler_dry_sand_permittivity(loss_tangent_dry=dry_loss_tangent)
    eps_r = eps_dry.real + b_r * mv + c_r * (mv ** 2)

    # Scale 1.4 GHz imaginary increment to freq_ghz (1.2575 GHz) using free-water loss ratio
    fw_f = _debye_free_water_permittivity(freq_ghz=freq_ghz, sigma_eff_s_m=0.05)
    fw_14 = _debye_free_water_permittivity(freq_ghz=1.4, sigma_eff_s_m=0.05)
    scale_i = abs(fw_f.imag) / max(abs(fw_14.imag), 1e-6)
    eps_i_inc = max(b_i * mv + c_i * (mv ** 2), 0.0) * scale_i
    eps_i = abs(eps_dry.imag) + eps_i_inc
    return complex(float(eps_r), -float(eps_i))


# ==============================================================================
# 5. COMPETING ROUGH-SURFACE MODEL H2 (SPM/IEM & OH ET AL. 1992)
# ==============================================================================
def oh1992_backscatter_db(
    theta_i_deg: float,
    ks: float,
    eps_real: float = 3.0,
) -> dict[str, float]:
    """Oh, Sarabandi & Ulaby (1992, IEEE TGRS 30(2):370-381) empirical polarimetric model
    for bare rough soil surfaces (valid for 0.1 <= ks <= 6.0, 20 <= theta <= 70 deg).

    Equations (5)-(8) of Oh et al. (1992):
      Gamma_0 = |(1 - sqrt(eps)) / (1 + sqrt(eps))|^2
      sqrt(p) = sqrt(sigma_HH / sigma_VV) = 1 - (2*theta/pi)^(1/(3*Gamma_0)) * exp(-ks)
      q = sigma_HV / sigma_VV = 0.23 * sqrt(Gamma_0) * (1 - exp(-ks))
      sigma_VV = (g * cos^3(theta) / sqrt(p)) * (Gamma_v(theta) + Gamma_h(theta))
      g = 0.7 * (1 - exp(-0.65 * (ks)^1.8))
    """
    ti = math.radians(theta_i_deg)
    ks = max(float(ks), 1e-4)
    g0 = abs((1.0 - math.sqrt(eps_real)) / (1.0 + math.sqrt(eps_real))) ** 2
    rh = abs(fresnel_reflection_coeff(theta_i_deg, eps_real, "H")) ** 2
    rv = abs(fresnel_reflection_coeff(theta_i_deg, eps_real, "V")) ** 2
    sqrt_p = max(1.0 - ((2.0 * ti / math.pi) ** (1.0 / (3.0 * g0))) * math.exp(-ks), 1e-4)
    p = sqrt_p * sqrt_p
    q = max(0.23 * math.sqrt(g0) * (1.0 - math.exp(-ks)), 1e-6)
    g = 0.7 * (1.0 - math.exp(-0.65 * (ks ** 1.8)))
    sig_vv = max((g * (math.cos(ti) ** 3) / sqrt_p) * (rv + rh), 1e-10)
    sig_hh = p * sig_vv
    sig_hv = q * sig_vv
    return {
        "hh_db": float(linear_to_db(sig_hh)),
        "vv_db": float(linear_to_db(sig_vv)),
        "hv_db": float(linear_to_db(sig_hv)),
        "hv_minus_hh_db": float(linear_to_db(sig_hv / sig_hh)),
    }


def _oh92_predict_hv_drop_from_hh_drop(
    theta_i_deg: float,
    delta_hh_db: float,
    ks_baseline: float = 0.60,
    eps_real: float = 3.0,
) -> tuple[float, float]:
    """Under H2b (Oh 1992 surface roughness smoothing at fixed dielectric permittivity),
    find the smoothed ks_post that reproduces delta_hh_db, and return (delta_hv_db, delta_hv_minus_hh_db).
    """
    base = oh1992_backscatter_db(theta_i_deg, ks_baseline, eps_real=eps_real)
    target_hh = base["hh_db"] + delta_hh_db

    def resid(log_ks: float) -> float:
        return oh1992_backscatter_db(theta_i_deg, math.exp(log_ks), eps_real=eps_real)["hh_db"] - target_hh

    lo, hi = math.log(0.02), math.log(3.5)
    f_lo, f_hi = resid(lo), resid(hi)
    if f_lo * f_hi > 0:
        # Clamp if extreme positive shift
        ks_post = math.exp(hi if abs(f_hi) < abs(f_lo) else lo)
    else:
        ks_post = math.exp(brentq(resid, lo, hi, xtol=1e-6))
    post = oh1992_backscatter_db(theta_i_deg, ks_post, eps_real=eps_real)
    d_hv = post["hv_db"] - base["hv_db"]
    d_ratio = post["hv_minus_hh_db"] - base["hv_minus_hh_db"]
    return float(d_hv), float(d_ratio)


# ==============================================================================
# 6. DIELECTRIC MOISTURE INVERSION & H1 vs H2 MODEL COMPARISON (WORKSTREAM 2)
# ==============================================================================
def invert_moisture_from_delta_tau(
    delta_tau: float,
    sand_thickness_m: float = 0.40,
    freq_ghz: float = NISAR_L_FREQ_GHZ,
    dry_loss_tangent: float = 0.004,
) -> dict[str, float]:
    """Invert effective volumetric moisture Delta m_v (Dobson 1985 & Hallikainen 1985),
    dielectric loss increment Delta eps'', and equivalent ionic conductivity sigma_eff
    from an inverted one-way optical-depth increase Delta tau over sand thickness h.
    """
    if delta_tau <= 0.0:
        return {
            "delta_kappa_e_np_m": 0.0,
            "delta_eps_imag": 0.0,
            "delta_mv_dobson": 0.0,
            "delta_mv_hallikainen": 0.0,
            "effective_sigma_s_m": 0.0,
        }
    eps_dry = matzler_dry_sand_permittivity(loss_tangent_dry=dry_loss_tangent)
    _, kappa_dry, _ = attenuation_constant_np_m(eps_dry.real, eps_imag=abs(eps_dry.imag), freq_ghz=freq_ghz)
    target_kappa = kappa_dry + float(delta_tau) / float(sand_thickness_m)

    # Exact Delta eps'' at baseline eps'
    def kappa_from_epsi(epsi: float) -> float:
        return attenuation_constant_np_m(eps_dry.real, eps_imag=epsi, freq_ghz=freq_ghz)[1] - target_kappa

    epsi_tot = brentq(kappa_from_epsi, abs(eps_dry.imag), 10.0, xtol=1e-7)
    delta_epsi = max(epsi_tot - abs(eps_dry.imag), 0.0)
    # Equivalent bulk ionic conductivity (if pure saline crust loss): eps''_cond = sigma / (2*pi*f*eps_0)
    sigma_eq = delta_epsi * (2.0 * math.pi * freq_ghz * 1.0e9 * EPS_0_F_M)

    # Dobson (1985) inversion
    def resid_dobson(mv: float) -> float:
        ec = dobson_sand_permittivity(mv, freq_ghz=freq_ghz, dry_loss_tangent=dry_loss_tangent)
        return attenuation_constant_np_m(ec.real, eps_imag=abs(ec.imag), freq_ghz=freq_ghz)[1] - target_kappa

    mv_dob = brentq(resid_dobson, 0.0, 0.35, xtol=1e-7) if resid_dobson(0.35) > 0 else 0.35

    # Hallikainen (1985) inversion
    def resid_hall(mv: float) -> float:
        ec = hallikainen_sand_permittivity(mv, freq_ghz=freq_ghz, dry_loss_tangent=dry_loss_tangent)
        return attenuation_constant_np_m(ec.real, eps_imag=abs(ec.imag), freq_ghz=freq_ghz)[1] - target_kappa

    mv_hall = brentq(resid_hall, 0.0, 0.35, xtol=1e-7) if resid_hall(0.35) > 0 else 0.35

    return {
        "delta_kappa_e_np_m": float(target_kappa - kappa_dry),
        "delta_eps_imag": float(delta_epsi),
        "delta_mv_dobson": float(mv_dob),
        "delta_mv_hallikainen": float(mv_hall),
        "effective_sigma_s_m": float(sigma_eq),
    }


def _h1_predict_interfluve_shift_db(
    delta_tau: float,
    theta_i_deg: float,
    base_int_hh_db: float,
    base_int_hv_db: float,
    surf_hh_db: float,
    surf_hv_db: float,
    eps_real_dry: float = 2.81,
    eps_real_post: float = 3.05,
) -> tuple[float, float]:
    """Forward H1 prediction of interfluve HH and HV backscatter shifts (dB) under a scalar
    one-way optical depth increase delta_tau, accounting for:
      1) exact two-way polarization-independent attenuation exp(-2*delta_tau/cos(theta_t)),
      2) exact Fresnel two-way transmissivity change T_HH^2 vs T_HV^2 for dry -> damp sand,
      3) exact additive smooth-sand surface floor sigma0_surf_pq (bounded by deep channel core).
    """
    theta_t = snell_refraction_angle_rad(theta_i_deg, eps_real_post)
    cos_t = math.cos(theta_t)
    atten = math.exp(-2.0 * max(delta_tau, 0.0) / cos_t)

    t_hh_ratio = fresnel_two_way_power_transmissivity(theta_i_deg, eps_real_post, "HH") / fresnel_two_way_power_transmissivity(
        theta_i_deg, eps_real_dry, "HH"
    )
    t_hv_ratio = fresnel_two_way_power_transmissivity(theta_i_deg, eps_real_post, "HV") / fresnel_two_way_power_transmissivity(
        theta_i_deg, eps_real_dry, "HV"
    )

    sig_int_hh = db_to_linear(base_int_hh_db)
    sig_int_hv = db_to_linear(base_int_hv_db)
    # Surface scattering floor cannot exceed the deep-channel sand floor (~1.5 dB below observed channel core)
    s_hh = min(db_to_linear(surf_hh_db), 0.70 * sig_int_hh)
    s_hv = min(db_to_linear(surf_hv_db), 0.70 * sig_int_hv)

    sub_hh_0 = max(sig_int_hh - s_hh, 1e-10)
    sub_hv_0 = max(sig_int_hv - s_hv, 1e-10)

    post_hh = s_hh + t_hh_ratio * sub_hh_0 * atten
    post_hv = s_hv + t_hv_ratio * sub_hv_0 * atten
    return float(linear_to_db(post_hh) - base_int_hh_db), float(linear_to_db(post_hv) - base_int_hv_db)


def invert_oman_cyclone_timeseries(
    df_ts: pd.DataFrame,
    sand_thickness_nom_m: float = 0.40,
    sand_thickness_bounds_m: tuple[float, float] = (0.20, 0.60),
    sigma_meas_db: float = 0.35,
) -> tuple[pd.DataFrame, list[ModelComparisonResult]]:
    """Jointly invert effective optical-depth increase Delta tau and volumetric moisture
    perturbation Delta m_v across the Oman post-cyclone (2019-2021) vs pre-cyclone (2015, 2017, 2018)
    PALSAR-2 HH & HV time series (plus Selima control), and formally compare H1 vs H2a/H2b via AIC/BIC.
    """
    df = df_ts.copy()
    df_p2 = df[(df["sensor"] == "ALOS2_PALSAR2") & (df["data_quality_flag"] == "VALID")].copy()
    df_p2["epoch"] = df_p2["epoch_label"].astype(int)

    rows: list[dict] = []
    # Collect Oman post-cyclone (2019-2021) residuals for formal H1 vs H2 AIC/BIC
    oman_h1_res_hh, oman_h1_res_hv, oman_h1_res_ratio = [], [], []
    oman_h2a_res_hh, oman_h2a_res_hv, oman_h2a_res_ratio = [], [], []
    oman_h2b_res_hh, oman_h2b_res_hv, oman_h2b_res_ratio = [], [], []
    oman_obs_ratio = []

    for cid, grp in df_p2.groupby("candidate_id", sort=False):
        tid = str(grp["target_id"].iloc[0])
        reg = str(grp["region"].iloc[0])
        linci = float(grp["linci_deg"].dropna().median())
        pre = grp[grp["epoch"].isin([2015, 2017, 2018])]
        post = grp[grp["epoch"].isin([2019, 2020, 2021])]
        if pre.empty or post.empty:
            continue

        base_int_hh = float(pre["interfluve_1_2km_hh_db"].median())
        base_int_hv = float(pre["interfluve_1_2km_hv_db"].median())
        base_core_hh = float(pre["channel_hh_db"].median())
        base_core_hv = float(pre["channel_hv_db"].median())
        # Surface scattering floor anchored by deep sand-filled channel core minus 1.5 dB residual tail
        surf_hh_db = base_core_hh - 1.5
        surf_hv_db = base_core_hv - 1.5

        for _, r in post.sort_values("epoch").iterrows():
            ep = int(r["epoch"])
            d_int_hh = float(r["interfluve_1_2km_hh_db"]) - base_int_hh
            d_int_hv = float(r["interfluve_1_2km_hv_db"]) - base_int_hv
            d_core_hh = float(r["channel_hh_db"]) - base_core_hh
            d_core_hv = float(r["channel_hv_db"]) - base_core_hv
            d_ratio = d_int_hv - d_int_hh

            # H1 MLE: 1 scalar parameter delta_tau per reach-epoch fitting BOTH HH and HV jointly
            def h1_sse(dtau: float) -> float:
                p_hh, p_hv = _h1_predict_interfluve_shift_db(
                    dtau, linci, base_int_hh, base_int_hv, surf_hh_db, surf_hv_db
                )
                return (p_hh - d_int_hh) ** 2 + (p_hv - d_int_hv) ** 2

            opt = minimize_scalar(h1_sse, bounds=(0.0, 2.5), method="bounded")
            dtau_mle = float(opt.x)
            h1_hh, h1_hv = _h1_predict_interfluve_shift_db(
                dtau_mle, linci, base_int_hh, base_int_hv, surf_hh_db, surf_hv_db
            )
            h1_ratio = h1_hv - h1_hh

            # 95% profile-likelihood / Gauss-Newton CI on delta_tau (from sigma_meas_db & local curvature)
            eps_fd = 1e-3
            p_hh_p, p_hv_p = _h1_predict_interfluve_shift_db(
                dtau_mle + eps_fd, linci, base_int_hh, base_int_hv, surf_hh_db, surf_hv_db
            )
            j_hh = (p_hh_p - h1_hh) / eps_fd
            j_hv = (p_hv_p - h1_hv) / eps_fd
            fisher_info = (j_hh ** 2 + j_hv ** 2) / (sigma_meas_db ** 2)
            se_dtau = 1.0 / math.sqrt(max(fisher_info, 1e-6))
            dtau_lo = max(0.0, dtau_mle - 1.96 * se_dtau)
            dtau_hi = dtau_mle + 1.96 * se_dtau

            # H2a: 2nd-order SPM/IEM roughness smoothing (1 parameter: ks ratio fitted jointly to HH & HV)
            # d_hh = x, d_hv = 2*x => least-squares x_hat = (d_hh + 2*d_hv) / 5
            # Also evaluate HH-anchored prediction (d_hh_pred = d_hh, d_hv_pred = 2*d_hh) -> wait:
            # Joint MLE is fairer to H2a! Let's use joint MLE x_hat = (d_int_hh + 2*d_int_hv) / 5
            x_spm = (d_int_hh + 2.0 * d_int_hv) / 5.0
            h2a_hh = x_spm
            h2a_hv = 2.0 * x_spm
            h2a_ratio = h2a_hv - h2a_hh

            # H2b: Oh et al. (1992) bare-soil polarimetric roughness smoothing (1 parameter: ks_post fitting HH & HV jointly)
            base_oh = oh1992_backscatter_db(linci, ks=0.60, eps_real=3.0)

            def h2b_sse(log_ks: float) -> float:
                cur = oh1992_backscatter_db(linci, ks=math.exp(log_ks), eps_real=3.0)
                return ((cur["hh_db"] - base_oh["hh_db"]) - d_int_hh) ** 2 + (
                    (cur["hv_db"] - base_oh["hv_db"]) - d_int_hv
                ) ** 2

            opt_oh = minimize_scalar(h2b_sse, bounds=(math.log(0.05), math.log(3.0)), method="bounded")
            post_oh = oh1992_backscatter_db(linci, ks=math.exp(float(opt_oh.x)), eps_real=3.0)
            h2b_hh = post_oh["hh_db"] - base_oh["hh_db"]
            h2b_hv = post_oh["hv_db"] - base_oh["hv_db"]
            h2b_ratio = h2b_hv - h2b_hh

            # Invert dielectric loss & moisture across sand thickness nominal + bounds
            inv_nom = invert_moisture_from_delta_tau(dtau_mle, sand_thickness_m=sand_thickness_nom_m)
            inv_thick = invert_moisture_from_delta_tau(dtau_lo, sand_thickness_m=sand_thickness_bounds_m[1])
            inv_thin = invert_moisture_from_delta_tau(dtau_hi, sand_thickness_m=sand_thickness_bounds_m[0])

            rows.append(
                {
                    "target_id": tid,
                    "candidate_id": cid,
                    "region": reg,
                    "epoch": ep,
                    "linci_deg": round(linci, 2),
                    "base_int_hh_db": round(base_int_hh, 3),
                    "base_int_hv_db": round(base_int_hv, 3),
                    "delta_int_hh_db": round(d_int_hh, 3),
                    "delta_int_hv_db": round(d_int_hv, 3),
                    "delta_core_hh_db": round(d_core_hh, 3),
                    "delta_core_hv_db": round(d_core_hv, 3),
                    "delta_hv_minus_hh_db": round(d_ratio, 3),
                    "delta_tau_mle": round(dtau_mle, 4),
                    "delta_tau_ci95_lo": round(dtau_lo, 4),
                    "delta_tau_ci95_hi": round(dtau_hi, 4),
                    "h1_pred_hh_db": round(h1_hh, 3),
                    "h1_pred_hv_db": round(h1_hv, 3),
                    "h1_pred_hv_minus_hh_db": round(h1_ratio, 3),
                    "h1_resid_hv_minus_hh_db": round(d_ratio - h1_ratio, 3),
                    "h2a_spm_pred_hh_db": round(h2a_hh, 3),
                    "h2a_spm_pred_hv_db": round(h2a_hv, 3),
                    "h2a_spm_pred_hv_minus_hh_db": round(h2a_ratio, 3),
                    "h2b_oh92_pred_hh_db": round(h2b_hh, 3),
                    "h2b_oh92_pred_hv_db": round(h2b_hv, 3),
                    "h2b_oh92_pred_hv_minus_hh_db": round(h2b_ratio, 3),
                    "delta_eps_imag_h040m": round(inv_nom["delta_eps_imag"], 4),
                    "delta_mv_dobson_h040m_pct": round(inv_nom["delta_mv_dobson"] * 100.0, 3),
                    "delta_mv_dobson_lo_h060m_pct": round(inv_thick["delta_mv_dobson"] * 100.0, 3),
                    "delta_mv_dobson_hi_h020m_pct": round(inv_thin["delta_mv_dobson"] * 100.0, 3),
                    "delta_mv_hallikainen_h040m_pct": round(inv_nom["delta_mv_hallikainen"] * 100.0, 3),
                    "effective_sigma_s_m_h040m": round(inv_nom["effective_sigma_s_m"], 5),
                }
            )

            if reg == "Oman_Dhofar_Nejd":
                oman_obs_ratio.append(d_ratio)
                oman_h1_res_hh.append(d_int_hh - h1_hh)
                oman_h1_res_hv.append(d_int_hv - h1_hv)
                oman_h1_res_ratio.append(d_ratio - h1_ratio)

                oman_h2a_res_hh.append(d_int_hh - h2a_hh)
                oman_h2a_res_hv.append(d_int_hv - h2a_hv)
                oman_h2a_res_ratio.append(d_ratio - h2a_ratio)

                oman_h2b_res_hh.append(d_int_hh - h2b_hh)
                oman_h2b_res_hv.append(d_int_hv - h2b_hv)
                oman_h2b_res_ratio.append(d_ratio - h2b_ratio)

    df_inv = pd.DataFrame(rows)

    # Formal AIC / AICc / BIC across the N_obs = 2 * N_reach_epochs (HH + HV) joint Oman observations.
    # Each model uses k = N_reach_epochs scalar physical parameters (one Delta tau OR one roughness ratio per reach-epoch)
    # plus 1 residual variance parameter (estimated via MLE sigma^2 = RSS / N_obs), keeping k IDENTICAL across H1, H2a, H2b
    # so AIC/BIC differences reflect pure physical goodness-of-fit without complexity bias.
    n_re = len(oman_h1_res_hh)
    n_obs = 2 * n_re
    k_params = n_re + 1

    raw_comp = []
    for name, code, r_hh, r_hv, r_rat in [
        ("H1: Two-Layer Dielectric Sand-Mantle Attenuation", "H1", oman_h1_res_hh, oman_h1_res_hv, oman_h1_res_ratio),
        ("H2a: Second-Order SPM/IEM Surface Roughness Smoothing", "H2a", oman_h2a_res_hh, oman_h2a_res_hv, oman_h2a_res_ratio),
        ("H2b: Oh et al. (1992) Bare-Soil Roughness Smoothing", "H2b", oman_h2b_res_hh, oman_h2b_res_hv, oman_h2b_res_ratio),
    ]:
        a_hh = np.asarray(r_hh, dtype=np.float64)
        a_hv = np.asarray(r_hv, dtype=np.float64)
        a_rat = np.asarray(r_rat, dtype=np.float64)
        rss = float(np.sum(a_hh ** 2) + np.sum(a_hv ** 2))
        rmse_hh = float(np.sqrt(np.mean(a_hh ** 2)))
        rmse_hv = float(np.sqrt(np.mean(a_hv ** 2)))
        rmse_rat = float(np.sqrt(np.mean(a_rat ** 2)))
        rmse_joint = float(math.sqrt(rss / max(n_obs, 1)))
        # Exact Gaussian profile log-likelihood at MLE sigma^2 = rss / n_obs
        sigma2_mle = max(rss / max(n_obs, 1), 1e-12)
        ll = -0.5 * n_obs * (math.log(2.0 * math.pi * sigma2_mle) + 1.0)
        aic = 2.0 * k_params - 2.0 * ll
        aicc = aic + (2.0 * k_params * (k_params + 1.0)) / max(n_obs - k_params - 1.0, 1.0)
        bic = k_params * math.log(max(n_obs, 1)) - 2.0 * ll
        raw_comp.append(
            {
                "model_name": name,
                "hypothesis_code": code,
                "n_obs": n_obs,
                "n_params": k_params,
                "rmse_hh_db": rmse_hh,
                "rmse_hv_db": rmse_hv,
                "rmse_hv_minus_hh_db": rmse_rat,
                "rmse_joint_db": rmse_joint,
                "mean_bias_hv_minus_hh_db": float(np.mean(a_rat)),
                "log_likelihood": ll,
                "aic": aic,
                "aicc": aicc,
                "bic": bic,
            }
        )

    min_aic = min(x["aic"] for x in raw_comp)
    min_bic = min(x["bic"] for x in raw_comp)
    comparisons = [
        ModelComparisonResult(
            model_name=x["model_name"],
            hypothesis_code=x["hypothesis_code"],
            n_obs=x["n_obs"],
            n_params=x["n_params"],
            rmse_hh_db=round(x["rmse_hh_db"], 4),
            rmse_hv_db=round(x["rmse_hv_db"], 4),
            rmse_hv_minus_hh_db=round(x["rmse_hv_minus_hh_db"], 4),
            rmse_joint_db=round(x["rmse_joint_db"], 4),
            mean_bias_hv_minus_hh_db=round(x["mean_bias_hv_minus_hh_db"], 4),
            log_likelihood=round(x["log_likelihood"], 2),
            aic=round(x["aic"], 2),
            aicc=round(x["aicc"], 2),
            bic=round(x["bic"], 2),
            delta_aic=round(x["aic"] - min_aic, 2),
            delta_bic=round(x["bic"] - min_bic, 2),
        )
        for x in raw_comp
    ]
    return df_inv, comparisons
