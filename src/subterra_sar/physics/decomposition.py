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

Round-8 polarity-aware machinery (surgical fix directive, McCauley et
al. 1986 RR-1/RR-2): buried paleochannels appear BOTH as dark
unconsolidated fill AND bright calcrete/cemented gravel, so one-sided
dark-only contrast inverts the RR-2 channels.  The Span-based two-sided
differential hunts BOTH signs:
  delta_sigma_sub = 10log10(Span_L) - 10log10(Span_S)
    Span_L = HHHH + 2*HVHV (DHDH) | + VVVV (quad)
    Span_S = RHRH + RVRV  (CRNA compact-pol covariance trace)
  |delta| > 3.5 dB -> + : buried calcrete/gravel under smooth sand (RR-2)
                      - : smooth buried alluvial fill under rough surface (RR-1)
and the L-only fallback uses the two-sided local-background contrast
|L_HH_dB - local_median(2.5 km)| so bright RR-2 reaches score positively.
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


# ------------------------------------------- round-8 polarity-aware additions
TWO_SIDED_DELTA_THRESHOLD_DB = 3.5


def span_power(l_hh, l_hv, l_vv=None):
    """Observable total-power (Span) proxy of the L-band covariance set.

    DHDH (reciprocity HV == VH):  Span = HHHH + 2*HVHV.
    Quad-pol:                     Span = HHHH + 2*HVHV + VVVV.
    """
    hh = np.asarray(l_hh, np.float64)
    hv = np.asarray(l_hv, np.float64)
    out = hh + 2.0 * hv
    if l_vv is not None:
        out = out + np.asarray(l_vv, np.float64)
    return out


def compact_span_power(s_hh, s_vv):
    """Compact-pol (CRNA) Span proxy = 2x2 covariance trace RHRH + RVRV.

    The reader maps the compact-pol covariance terms onto pol keys
    (RHRH -> HH, RVRV -> VV), so Span_S = s_hh + s_vv.
    """
    return (np.asarray(s_hh, np.float64)
            + np.asarray(s_vv, np.float64))


def two_sided_delta_sigma_sub_db(l_span_filt, s_span_filt):
    """Polarity-aware cross-frequency differential (Span-based, dB).

    delta_sigma_sub = 10log10(Span_L) - 10log10(Span_S) with BOTH signs
    hunted at |delta| > 3.5 dB (round-8 directive):
      + : buried calcrete/cemented gravel under smooth sand (RR-2)
      - : smooth buried alluvial fill under a rough surface (RR-1)
    Modern irrigated blocks/canals are bright in BOTH bands -> delta ~ 0
    and are separated from genuine buried reaches by construction.
    """
    return lin_to_db(l_span_filt) - lin_to_db(s_span_filt)


def two_sided_local_contrast_db(l_hh_db_filt, valid_mask=None,
                                window_m=2500.0, pixel_m=20.0):
    """Two-sided local-background contrast |L_HH_dB - local median| (dB).

    L-only fallback (S-band absent): the local background is a ~window_m
    median field (block-median on a window_m/2 grid, bilinearly
    upsampled), so BOTH RR-1 dark fill and RR-2 bright calcrete score
    positively (one-sided dark-only contrast inverted RR-2 reaches).
    valid_mask (e.g. the 500 m-eroded swath mask) excludes swath-edge
    garbage from every median.
    """
    img = np.asarray(l_hh_db_filt, np.float64)
    mask = (np.isfinite(img) if valid_mask is None
            else np.asarray(valid_mask, bool) & np.isfinite(img))
    win_px = max(int(round(window_m / float(pixel_m))), 1)
    block = max(win_px // 2, 1)
    H, W = img.shape
    ph, pw = (-H) % block, (-W) % block
    pad = np.pad(np.where(mask, img, np.nan), ((0, ph), (0, pw)),
                 mode="edge")
    with np.errstate(invalid="ignore"):
        coarse = np.nanmedian(pad.reshape(pad.shape[0] // block, block,
                                          pad.shape[1] // block, block),
                              axis=(1, 3))
    # nan holes (fully-invalid blocks) filled from valid neighbours
    if np.isnan(coarse).any():
        good = ~np.isnan(coarse)
        if good.any():
            from scipy.ndimage import distance_transform_edt
            idx = distance_transform_edt(~good,
                                         return_distances=False,
                                         return_indices=True)
            coarse = coarse[tuple(idx)]
        else:
            coarse = np.where(np.isnan(coarse), 0.0, coarse)
    from scipy.ndimage import zoom
    bg = zoom(coarse, block, order=1)[:H, :W]
    return np.abs(img - bg)


def two_sided_anomaly_score(two_sided_delta, d_vol,
                            threshold_db=TWO_SIDED_DELTA_THRESHOLD_DB):
    """Two-sided composite: Z(|delta|) * I(|delta| > thr) * (1 + Z(D_vol)).

    Blueprint eq. 3 with the polarity-aware contrast: both the +dB
    (RR-2 calcrete) and -dB (RR-1 dark fill) limbs of the differential
    score positively; the |delta|>thr indicator gates the background.
    """
    d = np.asarray(two_sided_delta, np.float64)
    a = np.abs(d)
    z_a = robust_zscore(a)
    indicator = (a > float(threshold_db)).astype(np.float64)
    z_dvol = robust_zscore(d_vol)
    return z_a * indicator * (1.0 + z_dvol)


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


def subsurface_decomposition(l_hh, l_hv, l_vv, s_hh, s_vv=None,
                            enl=16.0, window=5):
    """Full Agent 2 chain: filter -> indices -> composite score.

    l_vv may be None for DHDH dual-pol granules (HH/HV only); the mode is
    recorded as pol_mode in the result for provenance.

    Round-8 (surgical fix directive): delta_sigma_sub is now SPAN-based
    and POLARITY-AWARE (two-sided), replacing the one-sided co-pol-only
    differential that inverted RR-2 bright calcrete channels:

        delta_sigma_sub = 10log10(Span_L) - 10log10(Span_S)
        Span_L = HHHH + 2*HVHV (+ VVVV when quad)
        Span_S = RHRH + RVRV (CRNA compact covariance trace; s_hh + s_vv
                 with the reader's RHRH->HH / RVRV->VV key mapping;
                 co-pol only when s_vv is unavailable, recorded in
                 s_span_basis)
        score    = Z(|delta|) * I(|delta| > 3.5 dB) * (1 + Z(D_vol))

    Both signs are hunted: + (buried calcrete/gravel under smooth sand,
    RR-2) and - (smooth buried alluvial fill under rough surface, RR-1).

    Returns a dict of float32 arrays:
      delta_sigma_sub_db, d_vol, s_anom, s_hh_db, l_hh_db, filtered
      channels, pol_mode ("quad" | "dual"), delta_model, s_span_basis.
    """
    lf = filter_covariance_channels(l_hh, l_hv, l_vv, enl=enl, window=window)
    sf = {"HH": refined_lee(s_hh, window=window, enl=enl, guide=None)}
    l_span = span_power(lf["HH"], lf["HV"], lf["VV"])
    if s_vv is not None:
        sf["VV"] = refined_lee(s_vv, window=window, enl=enl, guide=None)
        s_span = compact_span_power(sf["HH"], sf["VV"])
        s_span_basis = "compact_trace_RHRH_plus_RVRV"
    else:
        s_span = sf["HH"]
        s_span_basis = "copol_only_RHRH (RVRV unavailable)"
    delta = two_sided_delta_sigma_sub_db(l_span, s_span)
    d_vol = depolarization_index(lf["HV"], lf["HH"], lf["VV"])
    s_anom = two_sided_anomaly_score(delta, d_vol)
    return {
        "l_filt": lf, "s_filt": sf,
        "pol_mode": "dual" if l_vv is None else "quad",
        "delta_model": ("span_two_sided (round-8 directive; McCauley 1986 "
                        "RR-1/RR-2 polarity)"),
        "s_span_basis": s_span_basis,
        "delta_sigma_sub_db": delta.astype(np.float32),
        "d_vol": d_vol.astype(np.float32),
        "s_anom": s_anom.astype(np.float32),
        "s_hh_db": lin_to_db(sf["HH"]).astype(np.float32),
        "l_hh_db": lin_to_db(lf["HH"]).astype(np.float32),
    }
