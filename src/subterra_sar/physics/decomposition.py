"""Polarimetric subsurface isolation indices (blueprint Section 2.2).

Implements exactly:
  delta_p = lambda_0 / (2 pi eps'')                      [skin depth]
  D_vol   = sigma0_L,HV / (sigma0_L,HH + sigma0_L,VV)     [depolarization]
  S_anom  = Z(delta_sigma_sub) * I(sigma_S,HH < -16 dB) * (1 + Z(D_vol))

Dual-pol (DHDH) mode: real NISAR Thar acquisitions ship HH/HV only
(e.g. NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_*; see
docs/literature_review.md row 10). With l_vv=None the observable-Span
depolarization proxy D_vol_dp = 2*HV / (HH + 2*HV) is used (reciprocity
VH == HV): the cross-pol fraction of the dual-pol total power, bounded
in [0, 1]. The mode is recorded in every output dict for provenance.
"""
import numpy as np

from .radiometry import lin_to_db, robust_zscore
from .speckle import refined_lee

# Blueprint Section 2.1 constants (hyper-arid aeolian sand).
LAMBDA_M = {"L": 0.240, "S": 0.094}
EPS_PRIME_DRY_SAND = 2.55
EPS_SECOND_DRY_SAND = 0.012
S_BAND_SURFACE_THRESHOLD_DB = -16.0


def skin_depth(lambda0_m, eps_second=EPS_SECOND_DRY_SAND):
    """Electromagnetic skin depth in a low-loss dielectric (metres).

    delta_p = lambda_0 / (2 * pi * eps''), the low-loss limit of the
    blueprint Section 2.1 expression.
    """
    return lambda0_m / (2.0 * np.pi * eps_second)


def delta_sigma_sub_db(l_hh_filt, s_hh_filt):
    """Cross-frequency subsurface penetration differential (dB).

    Both inputs are Refined-Lee-filtered LINEAR backscatter.
    """
    return lin_to_db(l_hh_filt) - lin_to_db(s_hh_filt)


def depolarization_index(l_hv_filt, l_hh_filt, l_vv_filt=None, eps=1e-12):
    """Subsurface volume depolarization index D_vol.

    Quad-pol:  D_vol = HV / (HH + VV)            (blueprint eq. 2).
    Dual-pol:  D_vol_dp = 2*HV / (HH + 2*HV)     (DHDH granules, l_vv=None).
    """
    hv = np.asarray(l_hv_filt, dtype=np.float64)
    hh = np.asarray(l_hh_filt, dtype=np.float64)
    if l_vv_filt is None:
        return 2.0 * hv / (hh + 2.0 * hv + eps)
    vv = np.asarray(l_vv_filt, dtype=np.float64)
    return hv / (hh + vv + eps)


def anomaly_score(delta_sigma_db, s_hh_filt, d_vol,
                  s_threshold_db=S_BAND_SURFACE_THRESHOLD_DB):
    """Composite subsurface anomaly score S_anom (blueprint eq. 3)."""
    z_delta = robust_zscore(delta_sigma_db)
    indicator = (lin_to_db(s_hh_filt) < s_threshold_db).astype(np.float64)
    z_dvol = robust_zscore(d_vol)
    return z_delta * indicator * (1.0 + z_dvol)


def anomaly_score_l_only(l_hh_filt, d_vol):
    """L-band-only susceptibility surrogate (S-band grid ABSENT case).

    NOT blueprint eq. 3 (which requires S-HH): the L-only observable is
    S_live = Z(-L_HH_dB) * (1 + Z(D_vol)), which peaks where the L-band
    return is anomalously dark AND the cross-pol fraction is elevated --
    the dual-pol signature of a smooth buried channel under dry aeolian
    sand. Every downstream record must label this a surrogate
    (s_band=ABSENT provenance); burial-depth inversion is withheld in this
    mode because delta_sigma_sub is not observable.
    """
    hh_db = lin_to_db(l_hh_filt)
    z_dark = robust_zscore(-hh_db)
    z_dvol = robust_zscore(d_vol)
    return z_dark * (1.0 + z_dvol)


def idealized_burial_depth_m(delta_db, skin_depth_m):
    """First-order burial depth from two-way attenuation in dry sand.

    delta_dB = 8.686 * 2d / delta_p  ->  d = delta_dB * delta_p / 17.37.
    Assumes a homogeneous sand half-space with eps'=2.55, eps''=0.012 and
    that the S-band return is purely surface scattering. Report alongside
    these assumptions; it is an idealized estimate, not an inversion.
    """
    return float(delta_db) * float(skin_depth_m) / 17.37


def filter_covariance_channels(l_hh, l_hv, l_vv=None, enl=16.0, window=5):
    """Refined-Lee filter each channel with the total power as edge guide.

    Dual-pol (l_vv=None): the guide is the observable Span proxy HH + 2*HV.
    """
    hh = np.asarray(l_hh, np.float64)
    hv = np.asarray(l_hv, np.float64)
    if l_vv is None:
        guide = hh + 2.0 * hv
        vv_out = None
    else:
        vv = np.asarray(l_vv, np.float64)
        guide = hh + 2.0 * hv + vv
        vv_out = refined_lee(l_vv, window=window, enl=enl, guide=guide)
    return {
        "HH": refined_lee(l_hh, window=window, enl=enl, guide=guide),
        "HV": refined_lee(l_hv, window=window, enl=enl, guide=guide),
        "VV": vv_out,
    }


def subsurface_decomposition(l_hh, l_hv, l_vv, s_hh, enl=16.0, window=5):
    """Full Agent 2 chain: filter -> indices -> composite score.

    l_vv may be None for DHDH dual-pol granules (HH/HV only); the mode is
    recorded as pol_mode in the result for provenance.

    Returns a dict of float32 arrays:
      delta_sigma_sub_db, d_vol, s_anom, s_hh_db, l_hh_db, filtered channels,
      pol_mode ("quad" | "dual").
    """
    lf = filter_covariance_channels(l_hh, l_hv, l_vv, enl=enl, window=window)
    sf = {"HH": refined_lee(s_hh, window=window, enl=enl, guide=None)}
    delta = delta_sigma_sub_db(lf["HH"], sf["HH"])
    d_vol = depolarization_index(lf["HV"], lf["HH"], lf["VV"])
    s_anom = anomaly_score(delta, sf["HH"], d_vol)
    return {
        "l_filt": lf, "s_filt": sf,
        "pol_mode": "dual" if l_vv is None else "quad",
        "delta_sigma_sub_db": delta.astype(np.float32),
        "d_vol": d_vol.astype(np.float32),
        "s_anom": s_anom.astype(np.float32),
        "s_hh_db": lin_to_db(sf["HH"]).astype(np.float32),
        "l_hh_db": lin_to_db(lf["HH"]).astype(np.float32),
    }
