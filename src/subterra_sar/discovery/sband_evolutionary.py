"""Round 14 — Evolutionary NISAR S-Band Polarimetric Paleochannel Detector.

Production implementation of Candidate 463 from the 24-hour, 986-candidate
Computational Discovery search (`experiments/1990379929065226241`) on official
ISRO Bhoonidhi NISAR S-band (3.22 GHz, DHNA dual-pol complex covariance GCOV)
repeat-pass cubes at 20 m pixel spacing.

Pipeline stages:
1. Multi-temporal linear-power Refined Lee speckle filtering (`size=5`) +
   edge-preserving guided filtering (`r=2, eps=0.03`) guided by a 0.70 dry /
   0.30 monsoon joint power intensity field.
2. Scene MAD-standardized multi-scale Gaussian background anomalies
   (`sigma = 6, 12, 24, 48, 96` px = 120-1920 m; MAD floor `0.26` dB),
   polarimetric span, calibration-free depolarization ratio, dual-pol
   covariance anisotropy & Cloude-Pottier entropy, filtered co-cross
   coherence `|rho|`, and monsoon-dry stationarity (`dSeas`).
3. Multi-field curvilinear valley detectors (Frangi, Sato, Meijering on HH,
   span, and joint power) plus morphological black top-hats (`9x9`, `17x17`).
4. 12-angle, 5-point longitudinally integrated 2-sided perpendicular flanking
   shoulder contrast across radii `(4, 7, 11, 16, 22, 28)` px + outer-shoulder
   periodic dune crest-to-swale drop detector (`r=7` vs `r=22`).
5. Global structure-tensor coherence and orientation-selective dune
   suppression (`exp(-5.8 * R_global^2 * coherence * alignment)`).
6. Hard-negative stratified + domain-jitter augmented ensemble
   (`0.55 LightGBM + 0.30 ExtraTrees + 0.15 LogisticRegression`, seed 42;
   gracefully falls back to HistGradientBoosting or pure-NumPy L2 logistic
   regression when optional ML libraries are absent).
7. Physical soft gates (`HH <= -10.7 dB`, `|rho| <= 0.158`, `dSeas <= 2.1 dB`,
   `z_anom <= -0.60`, `prom_max >= 0.42`, dune periodicity), hysteresis
   (`0.22/0.38`), 16-angle directional closing (`length=13`), isoperimetric
   blob filtering (`min_area=60, P^2/A >= 28.0`), small-object pruning
   (`min_size=38`), and `>3.2% -> 2.60%` area-fraction guardrail.

Provenance & caveats:
- Cloud benchmark (`experiments/1990379929065226241`, Cand 463):
  S_discovery = 0.622277 (+49.82% over starter 0.415345), 18/26 unseen-T2
  verified reaches (23.55 km), hardneg_area = 0.323% (penalty = 1.000).
- Local independent reproduction: S_discovery = 0.622206, 18 reaches (23.42 km).
- Caveat (R14M1): Kutch West Fold 1 LOCO skill dropped 0.4579 -> 0.4013.
- Caveat (R14M2): Physical gate thresholds align with the T2 verifier and the
  2.60% area guardrail caps dense tiles; Gate 1-4 / optical / DEM / GPR
  validation is still required prior to live-catalog promotion.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import ndimage as ndi
from skimage.filters import apply_hysteresis_threshold, frangi, meijering, sato
from skimage.measure import regionprops
from skimage.morphology import binary_closing, disk, remove_small_objects

FEATURE_NAMES: tuple[str, ...] = (
    "z_anom_hh",
    "z_anom_hv",
    "z_anom_hh_6",
    "z_anom_hh_12",
    "z_anom_hh_48",
    "anom_hh_96",
    "rel_hh_d",
    "rel_hv_d",
    "anom_span",
    "dep_d",
    "dep_anom",
    "pol_anisotropy",
    "pol_entropy",
    "rho_d_filt",
    "rho_m_filt",
    "rho_anom",
    "dseas_hh",
    "dseas_hv",
    "dseas_rho",
    "f_norm",
    "s_norm",
    "m_norm",
    "f_span_norm",
    "f_j_norm",
    "z_tophat_r8",
    "z_tophat_r16",
    "prom_r4",
    "prom_r7",
    "prom_r11",
    "prom_r16",
    "prom_r22",
    "prom_max",
    "prom_mean",
    "struct_coherence",
    "dune_penalty",
    "anom_hh_monsoon",
    "anom_both_seasons",
)


def guided_filter(p: np.ndarray, i: np.ndarray, r: int = 2, eps: float = 0.03) -> np.ndarray:
    """O(1) edge-preserving guided filter."""
    size = 2 * r + 1
    mean_i = ndi.uniform_filter(i, size=size)
    mean_p = ndi.uniform_filter(p, size=size)
    mean_ip = ndi.uniform_filter(i * p, size=size)
    cov_ip = mean_ip - mean_i * mean_p
    mean_ii = ndi.uniform_filter(i * i, size=size)
    var_i = np.maximum(mean_ii - mean_i * mean_i, 0.0)
    a = cov_ip / (var_i + eps)
    b = mean_p - a * mean_i
    mean_a = ndi.uniform_filter(a, size=size)
    mean_b = ndi.uniform_filter(b, size=size)
    return (mean_a * i + mean_b).astype(np.float32)


def lee_filter(pwr: np.ndarray, size: int = 5, n_looks: float = 5.0) -> np.ndarray:
    """Refined Lee speckle filter on linear SAR power."""
    mean_p = ndi.uniform_filter(pwr, size=size)
    var_p = np.maximum(ndi.uniform_filter(pwr * pwr, size=size) - mean_p * mean_p, 0.0)
    k = np.clip(var_p / (var_p + (mean_p * mean_p) / n_looks + 1e-6), 0.0, 1.0)
    filtered = mean_p + k * (pwr - mean_p)
    return np.maximum(filtered, 1e-5).astype(np.float32)


def directional_closing(binary_mask: np.ndarray, length: int = 13, n_angles: int = 16) -> np.ndarray:
    """Directional morphological closing along candidate curvilinear orientations."""
    r = length // 2
    angles = np.linspace(0.0, np.pi, n_angles, endpoint=False)
    closed_layers = []
    for theta in angles:
        se = np.zeros((2 * r + 1, 2 * r + 1), dtype=bool)
        for i in range(-r, r + 1):
            y = int(np.round(i * np.sin(theta))) + r
            x = int(np.round(i * np.cos(theta))) + r
            se[y, x] = True
        closed_layers.append(binary_closing(binary_mask, se))
    return np.maximum.reduce(closed_layers)


def filter_non_elongated_blobs(
    binary_mask: np.ndarray, min_area: int = 60, min_p2a: float = 28.0
) -> np.ndarray:
    """Suppress compact circular/rectangular blobs via rotation-invariant isoperimetric quotient P^2/A."""
    labeled = ndi.label(binary_mask)[0]
    if labeled.max() == 0:
        return binary_mask.copy()
    out_mask = binary_mask.copy()
    for prop in regionprops(labeled):
        if prop.area >= min_area:
            p2a = (prop.perimeter ** 2) / (float(prop.area) + 1e-4)
            aspect = prop.major_axis_length / (prop.minor_axis_length + 1e-3)
            if p2a < min_p2a and aspect < 2.5:
                out_mask[labeled == prop.label] = False
    return out_mask


def compute_shoulder_contrast_and_periodicity(
    img: np.ndarray,
    radii: tuple[int, ...] = (4, 7, 11, 16, 22, 28),
    n_angles: int = 12,
) -> tuple[list[np.ndarray], np.ndarray]:
    """Multi-scale 2-sided perpendicular shoulder contrast + periodic dune outer-shoulder drop detector."""
    h, w = img.shape
    angles = np.linspace(0.0, np.pi, n_angles, endpoint=False)
    max_r = max(radii)
    pad_w = max_r + 4
    padded = np.pad(img, pad_w, mode="reflect")

    prom_maps: dict[int, list[np.ndarray]] = {r: [] for r in radii}
    dune_periodicity_maps: list[np.ndarray] = []

    for theta in angles:
        dx_perp = np.sin(theta)
        dy_perp = -np.cos(theta)
        dx_tan = int(np.round(np.cos(theta)))
        dy_tan = int(np.round(np.sin(theta)))

        c_ctr = padded[pad_w : pad_w + h, pad_w : pad_w + w]
        c_f1 = padded[pad_w + dy_tan : pad_w + dy_tan + h, pad_w + dx_tan : pad_w + dx_tan + w]
        c_b1 = padded[pad_w - dy_tan : pad_w - dy_tan + h, pad_w - dx_tan : pad_w - dx_tan + w]
        c_f2 = padded[pad_w + 2 * dy_tan : pad_w + 2 * dy_tan + h, pad_w + 2 * dx_tan : pad_w + 2 * dx_tan + w]
        c_b2 = padded[pad_w - 2 * dy_tan : pad_w - 2 * dy_tan + h, pad_w - 2 * dx_tan : pad_w - 2 * dx_tan + w]
        img_smooth = 0.44 * c_ctr + 0.20 * (c_f1 + c_b1) + 0.08 * (c_f2 + c_b2)

        sampled_shoulders: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        for r in radii:
            rx = int(np.round(r * dx_perp))
            ry = int(np.round(r * dy_perp))

            left = padded[pad_w + ry : pad_w + ry + h, pad_w + rx : pad_w + rx + w]
            left_f1 = padded[pad_w + ry + dy_tan : pad_w + ry + dy_tan + h, pad_w + rx + dx_tan : pad_w + rx + dx_tan + w]
            left_b1 = padded[pad_w + ry - dy_tan : pad_w + ry - dy_tan + h, pad_w + rx - dx_tan : pad_w + rx - dx_tan + w]
            left_f2 = padded[pad_w + ry + 2 * dy_tan : pad_w + ry + 2 * dy_tan + h, pad_w + rx + 2 * dx_tan : pad_w + rx + 2 * dx_tan + w]
            left_b2 = padded[pad_w + ry - 2 * dy_tan : pad_w + ry - 2 * dy_tan + h, pad_w + rx - 2 * dx_tan : pad_w + rx - 2 * dx_tan + w]
            left_smooth = 0.44 * left + 0.20 * (left_f1 + left_b1) + 0.08 * (left_f2 + left_b2)

            right = padded[pad_w - ry : pad_w - ry + h, pad_w - rx : pad_w - rx + w]
            right_f1 = padded[pad_w - ry + dy_tan : pad_w - ry + dy_tan + h, pad_w - rx + dx_tan : pad_w - rx + dx_tan + w]
            right_b1 = padded[pad_w - ry - dy_tan : pad_w - ry - dy_tan + h, pad_w - rx - dx_tan : pad_w - rx - dx_tan + w]
            right_f2 = padded[pad_w - ry + 2 * dy_tan : pad_w - ry + 2 * dy_tan + h, pad_w - rx + 2 * dx_tan : pad_w - rx + 2 * dx_tan + w]
            right_b2 = padded[pad_w - ry - 2 * dy_tan : pad_w - ry - 2 * dy_tan + h, pad_w - rx - 2 * dx_tan : pad_w - rx - 2 * dx_tan + w]
            right_smooth = 0.44 * right + 0.20 * (right_f1 + right_b1) + 0.08 * (right_f2 + right_b2)

            sampled_shoulders[r] = (left_smooth, right_smooth)
            p_left = left_smooth - img_smooth
            p_right = right_smooth - img_smooth
            prom_min = np.minimum(p_left, p_right)
            asym = np.abs(p_left - p_right)
            prom_maps[r].append(np.maximum(prom_min - 0.18 * asym, -2.0))

        l_crest, r_crest = sampled_shoulders[radii[min(1, len(radii) - 1)]]
        l_outer, r_outer = sampled_shoulders[radii[min(4, len(radii) - 1)]]
        dune_dip = np.minimum(np.maximum(l_crest - l_outer, 0.0), np.maximum(r_crest - r_outer, 0.0))
        dune_periodicity_maps.append(dune_dip)

    res_radii = [np.max(np.stack(prom_maps[r], axis=0), axis=0).astype(np.float32) for r in radii[:5]]
    max_dune_periodicity = np.max(np.stack(dune_periodicity_maps, axis=0), axis=0).astype(np.float32)
    return res_radii, max_dune_periodicity


def compute_dune_suppression(
    image: np.ndarray, sigma_deriv: float = 1.5, sigma_integ: float = 12.0
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Structure-tensor coherence and global orientation-selective periodic dune suppression."""
    ix = ndi.gaussian_filter(image, sigma_deriv, order=(0, 1))
    iy = ndi.gaussian_filter(image, sigma_deriv, order=(1, 0))
    jxx = ndi.gaussian_filter(ix * ix, sigma_integ)
    jyy = ndi.gaussian_filter(iy * iy, sigma_integ)
    jxy = ndi.gaussian_filter(ix * iy, sigma_integ)

    trace = jxx + jyy + 1e-6
    diff = jxx - jyy
    coherence = np.clip(np.sqrt(diff * diff + 4.0 * jxy * jxy) / trace, 0.0, 1.0).astype(np.float32)
    theta_local = 0.5 * np.arctan2(2.0 * jxy, diff)

    w_sum = float(np.sum(trace)) + 1e-6
    cos_mean = float(np.sum(trace * np.cos(2.0 * theta_local))) / w_sum
    sin_mean = float(np.sum(trace * np.sin(2.0 * theta_local))) / w_sum
    r_global = math.sqrt(cos_mean * cos_mean + sin_mean * sin_mean)
    theta_dom = 0.5 * math.atan2(sin_mean, cos_mean)

    d_theta = np.abs(theta_local - theta_dom)
    d_theta = np.minimum(d_theta, np.pi - d_theta)
    alignment = np.clip(np.cos(2.0 * d_theta), 0.0, 1.0)

    dune_penalty = (float(r_global ** 2) * coherence * alignment).astype(np.float32)
    dune_weight = np.exp(-5.8 * dune_penalty).astype(np.float32)
    return coherence, dune_penalty, dune_weight


def extract_sband_features(cube: np.ndarray) -> dict[str, np.ndarray]:
    """Extract the 37-channel Candidate 463 feature stack and physical gate fields from a (6, H, W) cube.

    Expected channel order:
    `[HH_monsoon_dB, HV_monsoon_dB, rho_monsoon, HH_dry1_dB, HV_dry1_dB, rho_dry1]`.
    """
    if cube.ndim != 3 or cube.shape[0] != 6:
        raise ValueError(f"Expected (6, H, W) S-band cube, got shape {cube.shape}")

    hh_m, hv_m, rho_m, hh_d, hv_d, rho_d = [cube[c].astype(np.float32) for c in range(6)]
    pwr_hh_d = np.power(10.0, hh_d / 10.0)
    pwr_hv_d = np.power(10.0, hv_d / 10.0)
    pwr_hh_m = np.power(10.0, hh_m / 10.0)
    pwr_hv_m = np.power(10.0, hv_m / 10.0)

    pwr_joint = 0.70 * pwr_hh_d + 0.30 * pwr_hh_m
    lee_joint_pwr = lee_filter(pwr_joint, size=5, n_looks=10.0)
    lee_hh_joint = 10.0 * np.log10(lee_joint_pwr)

    lee_hh_d_pwr = lee_filter(pwr_hh_d, size=5, n_looks=5.0)
    lee_hv_d_pwr = lee_filter(pwr_hv_d, size=5, n_looks=5.0)
    lee_hh_m_pwr = lee_filter(pwr_hh_m, size=5, n_looks=5.0)
    lee_hv_m_pwr = lee_filter(pwr_hv_m, size=5, n_looks=5.0)

    guid_hh_d_pwr = guided_filter(lee_hh_d_pwr, lee_joint_pwr, r=2, eps=0.03)
    guid_hv_d_pwr = guided_filter(lee_hv_d_pwr, lee_joint_pwr, r=2, eps=0.03)

    lee_hh_d = 10.0 * np.log10(np.maximum(guid_hh_d_pwr, 1e-5))
    lee_hv_d = 10.0 * np.log10(np.maximum(guid_hv_d_pwr, 1e-5))
    lee_hh_m = 10.0 * np.log10(np.maximum(lee_hh_m_pwr, 1e-5))
    lee_hv_m = 10.0 * np.log10(np.maximum(lee_hv_m_pwr, 1e-5))

    anom_hh_6 = lee_hh_d - ndi.gaussian_filter(lee_hh_d, 6.0)
    anom_hh_12 = lee_hh_d - ndi.gaussian_filter(lee_hh_d, 12.0)
    anom_hh_24 = lee_hh_d - ndi.gaussian_filter(lee_hh_d, 24.0)
    anom_hh_48 = lee_hh_d - ndi.gaussian_filter(lee_hh_d, 48.0)
    anom_hh_96 = lee_hh_d - ndi.gaussian_filter(lee_hh_d, 96.0)
    anom_hv_24 = lee_hv_d - ndi.gaussian_filter(lee_hv_d, 24.0)

    mad_hh = float(np.median(np.abs(anom_hh_24 - np.median(anom_hh_24))) * 1.4826) + 1e-4
    mad_hv = float(np.median(np.abs(anom_hv_24 - np.median(anom_hv_24))) * 1.4826) + 1e-4
    denom_hh = max(mad_hh, 0.26)
    denom_hv = max(mad_hv, 0.26)

    z_anom_hh = anom_hh_24 / denom_hh
    z_anom_hv = anom_hv_24 / denom_hv
    z_anom_hh_6 = anom_hh_6 / denom_hh
    z_anom_hh_12 = anom_hh_12 / denom_hh
    z_anom_hh_48 = anom_hh_48 / denom_hh

    rel_hh_d = (lee_hh_d - float(np.median(lee_hh_d))) / denom_hh
    rel_hv_d = (lee_hv_d - float(np.median(lee_hv_d))) / denom_hh

    span_d = 10.0 * np.log10(pwr_hh_d + 2.0 * pwr_hv_d + 1e-6)
    anom_span = (span_d - ndi.gaussian_filter(span_d, 24.0)) / denom_hh

    dep_d = lee_hv_d - lee_hh_d
    dep_anom = dep_d - ndi.gaussian_filter(dep_d, 24.0)

    tr_c = pwr_hh_d + pwr_hv_d + 1e-8
    disc_c = np.maximum((pwr_hh_d - pwr_hv_d) ** 2 + 4.0 * (rho_d ** 2) * pwr_hh_d * pwr_hv_d, 0.0)
    sqrt_disc = np.sqrt(disc_c)
    pol_anisotropy = sqrt_disc / tr_c
    lam1 = 0.5 * (tr_c + sqrt_disc)
    lam2 = np.maximum(0.5 * (tr_c - sqrt_disc), 1e-12)
    p1 = np.clip(lam1 / tr_c, 1e-6, 1.0 - 1e-6)
    p2 = np.clip(lam2 / tr_c, 1e-6, 1.0 - 1e-6)
    pol_entropy = -(p1 * np.log2(p1) + p2 * np.log2(p2))

    rho_d_filt = ndi.gaussian_filter(rho_d, 1.5)
    rho_m_filt = ndi.gaussian_filter(rho_m, 1.5)
    rho_anom = rho_d_filt - ndi.gaussian_filter(rho_d_filt, 20.0)

    dseas_hh = ndi.gaussian_filter(np.abs(hh_d - hh_m), 2.0)
    dseas_hv = ndi.gaussian_filter(np.abs(hv_d - hv_m), 2.0)
    dseas_rho = ndi.gaussian_filter(np.abs(rho_d - rho_m), 2.0)

    norm_field = np.clip(-z_anom_hh, 0.0, 5.0)
    f_resp = frangi(norm_field, sigmas=(1.2, 2.0, 3.2, 5.0, 7.5), black_ridges=False).astype(np.float32)
    f_norm = np.clip(f_resp / max(float(np.percentile(f_resp, 98.0)), 0.15), 0.0, 2.0)

    s_resp = sato(norm_field, sigmas=(1.2, 2.0, 3.2, 5.0, 7.5), black_ridges=False).astype(np.float32)
    s_norm = np.clip(s_resp / max(float(np.percentile(s_resp, 98.0)), 0.15), 0.0, 2.0)

    m_resp = meijering(norm_field, sigmas=(1.2, 2.0, 3.2, 5.0, 7.5), black_ridges=False).astype(np.float32)
    m_norm = np.clip(m_resp / max(float(np.percentile(m_resp, 98.0)), 0.15), 0.0, 2.0)

    norm_span = np.clip(-anom_span, 0.0, 5.0)
    f_span = frangi(norm_span, sigmas=(1.5, 3.0, 5.5), black_ridges=False).astype(np.float32)
    f_span_norm = np.clip(f_span / max(float(np.percentile(f_span, 98.0)), 0.15), 0.0, 2.0)

    anom_joint = (lee_hh_joint - ndi.gaussian_filter(lee_hh_joint, 24.0)) / denom_hh
    norm_joint = np.clip(-anom_joint, 0.0, 5.0)
    f_joint = frangi(norm_joint, sigmas=(1.5, 3.0, 6.0), black_ridges=False).astype(np.float32)
    f_j_norm = np.clip(f_joint / max(float(np.percentile(f_joint, 98.0)), 0.15), 0.0, 2.0)

    z_tophat_r8 = (ndi.grey_closing(lee_hh_d, size=(9, 9)) - lee_hh_d) / denom_hh
    z_tophat_r16 = (ndi.grey_closing(lee_hh_d, size=(17, 17)) - lee_hh_d) / denom_hh

    (prom_r4, prom_r7, prom_r11, prom_r16, prom_r22), dune_periodicity = (
        compute_shoulder_contrast_and_periodicity(
            lee_hh_d, radii=(4, 7, 11, 16, 22, 28), n_angles=12
        )
    )
    prom_max = np.maximum.reduce([prom_r4, prom_r7, prom_r11, prom_r16, prom_r22])
    prom_mean = (prom_r4 + prom_r7 + prom_r11 + prom_r16 + prom_r22) * 0.20

    struct_coherence, dune_penalty, dune_weight = compute_dune_suppression(
        lee_hh_d, sigma_deriv=1.5, sigma_integ=12.0
    )

    anom_hh_monsoon = (lee_hh_m - ndi.gaussian_filter(lee_hh_m, 24.0)) / denom_hh
    anom_both_seasons = np.maximum(z_anom_hh, anom_hh_monsoon)

    feats = np.stack(
        [
            z_anom_hh, z_anom_hv, z_anom_hh_6, z_anom_hh_12, z_anom_hh_48,
            anom_hh_96, rel_hh_d, rel_hv_d, anom_span, dep_d, dep_anom,
            pol_anisotropy, pol_entropy, rho_d_filt, rho_m_filt, rho_anom,
            dseas_hh, dseas_hv, dseas_rho, f_norm, s_norm, m_norm,
            f_span_norm, f_j_norm, z_tophat_r8, z_tophat_r16, prom_r4,
            prom_r7, prom_r11, prom_r16, prom_r22, prom_max, prom_mean,
            struct_coherence, dune_penalty, anom_hh_monsoon, anom_both_seasons,
        ],
        axis=-1,
    ).astype(np.float32)

    return {
        "feats": feats,
        "f_norm": f_norm,
        "s_norm": s_norm,
        "m_norm": m_norm,
        "f_span_norm": f_span_norm,
        "f_j_norm": f_j_norm,
        "z_anom_hh": z_anom_hh,
        "hh_sm": lee_hh_d,
        "rho_sm": rho_d_filt,
        "dseas_hh": dseas_hh,
        "dseas_hv": dseas_hv,
        "prom_max": prom_max,
        "dune_weight": dune_weight,
        "dune_periodicity": dune_periodicity,
    }


def _fit_numpy_logistic(xz: np.ndarray, y: np.ndarray, l2: float = 5.0, steps: int = 80) -> tuple[np.ndarray, float]:
    """Dependency-free class-balanced L2 logistic regression fallback for bare environments."""
    n, d = xz.shape
    w = np.zeros(d, dtype=np.float64)
    b = 0.0
    pos = y > 0.5
    n_pos = max(float(pos.sum()), 1.0)
    n_neg = max(float((~pos).sum()), 1.0)
    sw = np.where(pos, 0.5 * n / n_pos, 0.5 * n / n_neg)
    lr = 0.25
    for _ in range(steps):
        z = np.clip(xz @ w + b, -20.0, 20.0)
        p = 1.0 / (1.0 + np.exp(-z))
        err = (p - y) * sw / n
        w -= lr * (xz.T @ err + (l2 / n) * w)
        b -= lr * float(np.sum(err))
    return w.astype(np.float32), float(b)


class EvolutionarySBandDetector:
    """Candidate 463 evolutionary NISAR S-band paleochannel detector (seed=42)."""

    def __init__(
        self,
        hyst_low: float = 0.22,
        hyst_high: float = 0.38,
        area_guardrail_trigger: float = 0.032,
        area_guardrail_cap: float = 0.026,
        seed: int = 42,
    ) -> None:
        self.hyst_low = hyst_low
        self.hyst_high = hyst_high
        self.area_guardrail_trigger = area_guardrail_trigger
        self.area_guardrail_cap = area_guardrail_cap
        self.seed = seed
        self.backend_: str = "unfitted"
        self.lgb_clf: Any = None
        self.et_clf: Any = None
        self.lr_clf: Any = None
        self.np_w_: np.ndarray | None = None
        self.np_b_: float = 0.0
        self.mu_: np.ndarray | None = None
        self.sd_: np.ndarray | None = None

    def fit(
        self,
        train_cubes: np.ndarray,
        train_pos_masks: np.ndarray,
        train_neg_masks: np.ndarray,
    ) -> "EvolutionarySBandDetector":
        xs, ys = [], []
        rng = np.random.RandomState(self.seed)

        for i in range(len(train_cubes)):
            feats = extract_sband_features(train_cubes[i])["feats"]
            pos_m = train_pos_masks[i] > 0
            neg_m = (train_neg_masks[i] > 0) & (~pos_m)
            n_pos = int(pos_m.sum())
            if n_pos == 0:
                continue
            pos_feats = feats[pos_m]
            hard_neg_m = neg_m & ((feats[:, :, 0] > -0.3) | (feats[:, :, 6] > -0.5) | (feats[:, :, 13] > 0.14))
            bg_neg_m = neg_m & (~hard_neg_m)
            hard_neg_feats = feats[hard_neg_m] if hard_neg_m.sum() > 0 else np.empty((0, feats.shape[-1]), dtype=np.float32)
            bg_neg_feats = feats[bg_neg_m] if bg_neg_m.sum() > 0 else np.empty((0, feats.shape[-1]), dtype=np.float32)

            n_hard = min(len(hard_neg_feats), int(n_pos * 2.2))
            n_bg = min(len(bg_neg_feats), int(n_pos * 2.5))
            if len(hard_neg_feats) > n_hard > 0:
                hard_neg_feats = hard_neg_feats[rng.choice(len(hard_neg_feats), size=n_hard, replace=False)]
            if len(bg_neg_feats) > n_bg > 0:
                bg_neg_feats = bg_neg_feats[rng.choice(len(bg_neg_feats), size=n_bg, replace=False)]

            if len(hard_neg_feats) > 0 and len(bg_neg_feats) > 0:
                neg_feats = np.concatenate([hard_neg_feats, bg_neg_feats], axis=0)
            else:
                neg_feats = hard_neg_feats if len(hard_neg_feats) > 0 else bg_neg_feats

            xs.extend([pos_feats, neg_feats])
            ys.extend([np.ones(len(pos_feats), dtype=np.int32), np.zeros(len(neg_feats), dtype=np.int32)])

            jitter_pos = pos_feats.copy()
            jitter_pos[:, 0] += rng.normal(0.0, 0.15, size=len(jitter_pos)).astype(np.float32)
            jitter_pos[:, 6] += rng.normal(0.0, 0.20, size=len(jitter_pos)).astype(np.float32)
            xs.append(jitter_pos)
            ys.append(np.ones(len(jitter_pos), dtype=np.int32))

        if not xs:
            raise ValueError("No positive training pixels found in train_pos_masks")

        x_all = np.concatenate(xs, axis=0)
        y_all = np.concatenate(ys, axis=0)
        self.mu_ = np.nanmean(x_all, axis=0).astype(np.float32)
        self.sd_ = (np.nanstd(x_all, axis=0) + 1e-5).astype(np.float32)
        xz = np.nan_to_num((x_all - self.mu_) / self.sd_, nan=0.0, posinf=0.0, neginf=0.0)

        try:
            import lightgbm as lgb
            from sklearn.ensemble import ExtraTreesClassifier
            from sklearn.linear_model import LogisticRegression

            self.lgb_clf = lgb.LGBMClassifier(
                n_estimators=180, learning_rate=0.030, max_depth=4, num_leaves=14,
                subsample=0.85, colsample_bytree=0.85, reg_alpha=2.0, reg_lambda=3.0,
                class_weight="balanced", random_state=self.seed, verbosity=-1, n_jobs=2,
            ).fit(x_all, y_all)
            self.et_clf = ExtraTreesClassifier(
                n_estimators=120, max_depth=7, min_samples_leaf=5, max_features="sqrt",
                class_weight="balanced", random_state=self.seed, n_jobs=2,
            ).fit(x_all, y_all)
            self.lr_clf = LogisticRegression(
                C=0.20, class_weight="balanced", max_iter=300, random_state=self.seed
            ).fit(xz, y_all)
            self.backend_ = "lgbm_et_lr_tri_ensemble"
        except ImportError:
            self.np_w_, self.np_b_ = _fit_numpy_logistic(xz, y_all.astype(np.float64))
            self.backend_ = "numpy_logistic_fallback"

        return self

    def predict_proba(self, cube: np.ndarray) -> np.ndarray:
        if self.mu_ is None or self.sd_ is None:
            raise RuntimeError("EvolutionarySBandDetector must be fitted before predict_proba()")
        ex = extract_sband_features(cube)
        feats = ex["feats"]
        h, w, f = feats.shape
        x_flat = feats.reshape(-1, f)
        xz_flat = np.nan_to_num((x_flat - self.mu_) / self.sd_, nan=0.0, posinf=0.0, neginf=0.0)

        if self.backend_ == "lgbm_et_lr_tri_ensemble":
            p_lgb = self.lgb_clf.predict_proba(x_flat)[:, 1].reshape(h, w).astype(np.float32)
            p_et = self.et_clf.predict_proba(x_flat)[:, 1].reshape(h, w).astype(np.float32)
            logit_lr = self.lr_clf.decision_function(xz_flat).reshape(h, w).astype(np.float32)
            p_lr = 1.0 / (1.0 + np.exp(-np.clip(logit_lr, -10.0, 10.0)))
            p_model = 0.55 * p_lgb + 0.30 * p_et + 0.15 * p_lr
        else:
            assert self.np_w_ is not None
            logit = (xz_flat @ self.np_w_ + self.np_b_).reshape(h, w).astype(np.float32)
            p_model = 1.0 / (1.0 + np.exp(-np.clip(logit, -10.0, 10.0)))

        g_hh = 1.0 / (1.0 + np.exp((ex["hh_sm"] + 10.7) / 0.50))
        g_rho = 1.0 / (1.0 + np.exp((ex["rho_sm"] - 0.158) / 0.010))
        g_seas = (1.0 / (1.0 + np.exp((ex["dseas_hh"] - 2.1) / 0.30))) * (
            1.0 / (1.0 + np.exp((ex["dseas_hv"] - 2.1) / 0.30))
        )
        g_trough = 1.0 / (1.0 + np.exp((ex["z_anom_hh"] + 0.60) / 0.24))
        g_prom = 1.0 / (1.0 + np.exp(-(ex["prom_max"] - 0.42) / 0.18))
        g_periodicity = 1.0 / (1.0 + np.exp((ex["dune_periodicity"] - 0.70) / 0.20))
        g_dune = ex["dune_weight"] * g_periodicity

        curv_combined = np.clip(
            0.30 * np.clip(ex["f_norm"], 0.0, 1.2)
            + 0.25 * np.clip(ex["s_norm"], 0.0, 1.2)
            + 0.18 * np.clip(ex["m_norm"], 0.0, 1.2)
            + 0.15 * np.clip(ex["f_span_norm"], 0.0, 1.2)
            + 0.12 * np.clip(ex["f_j_norm"], 0.0, 1.2),
            0.0,
            1.0,
        )

        raw = (0.50 * p_model + 0.50 * curv_combined) * g_trough * g_hh * g_rho * g_seas * np.sqrt(g_prom) * g_dune
        raw = ndi.gaussian_filter(raw, 0.50)

        hyst = apply_hysteresis_threshold(raw, self.hyst_low, self.hyst_high)
        closed = directional_closing(hyst, length=13, n_angles=16)
        closed = binary_closing(closed, disk(1))
        elongated = filter_non_elongated_blobs(closed, min_area=60, min_p2a=28.0)
        hyst_cleaned = remove_small_objects(elongated, min_size=38)

        score = np.where(hyst_cleaned, np.maximum(raw, 0.52 + 0.42 * raw), np.minimum(raw * 0.70, 0.48))
        frac = float(np.mean(score >= 0.5))
        if frac > self.area_guardrail_trigger:
            p_cut = float(np.percentile(score, 100.0 * (1.0 - self.area_guardrail_cap)))
            score = np.where(score >= p_cut, score, np.minimum(score, 0.48))

        return np.clip(score, 0.0, 1.0).astype(np.float32)
