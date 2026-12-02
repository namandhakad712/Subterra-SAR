"""Dual-band burial-depth inversion (round 10, Priority 2).

Physics (blueprint eq., dry sand, two-way attenuation):

    delta_sigma_sub = 10log10(Span_L) - 10log10(Span_S)        [dB]
    d = |delta_sigma_sub| * delta_p_L / 17.37                  [m]

with delta_p_L = 3.18 m (eps'' = 0.012) and 17.37 = 2 * 8.686 dB
(two-way). Assumptions, all recorded next to every number:
  * homogeneous dry-sand half-space (eps' = 2.55, eps'' = 0.012);
  * the S-band return is purely SURFACE scatter (the L-only deep term is
    what the differential measures);
  * the L and S spans are co-registered and basis-matched (scene-median
    offset removed), so a featureless sand background has delta ~ 0.

Refusals are explicit: without a co-registered S grid the inversion returns
status "UNAVAILABLE" and depth None -- it never borrows the L-only contrast
as if it were a cross-frequency differential.
"""
from __future__ import annotations

import numpy as np

SKIN_DEPTH_L_M = 3.18
TWO_WAY_DB = 17.37
BAND_MIN_DB = 3.5
BAND_MAX_DB = 9.5


def invert_depth_m(delta_db, skin_depth_m=SKIN_DEPTH_L_M):
    """d = |delta| * delta_p / 17.37 (metres). NaN propagates."""
    d = np.abs(np.asarray(delta_db, dtype=np.float64))
    return d * float(skin_depth_m) / TWO_WAY_DB


def span_2col(hh, hv):
    """Dual-pol observable span proxy: HH + 2*HV (reciprocity VH == HV)."""
    return np.asarray(hh, np.float64) + 2.0 * np.asarray(hv, np.float64)


def delta_sigma_sub(l_span, s_span, background="median", sand_percentile=33.0):
    """Cross-frequency differential with a basis/background offset removed.

    background="median"  : scene median over finite pixels (round-9
                           decomposition convention);
    background="dimmest" : median over the dimmest tercile of the mean
                           brightness (round-8 same-pass fusion convention;
                           a featureless-sand proxy).
    Returns (delta_db, offset_db).
    """
    with np.errstate(invalid="ignore", divide="ignore"):
        d = 10.0 * np.log10(np.asarray(l_span, np.float64)) \
            - 10.0 * np.log10(np.asarray(s_span, np.float64))
    finite = np.isfinite(d)
    if not finite.any():
        return d, 0.0
    if background == "dimmest":
        with np.errstate(invalid="ignore"):
            bright = 0.5 * (10.0 * np.log10(np.asarray(l_span, np.float64))
                            + 10.0 * np.log10(np.asarray(s_span, np.float64)))
        thr = np.nanpercentile(bright, sand_percentile)
        sel = finite & (bright <= thr)
        offset = float(np.nanmedian(d[sel])) if sel.any() \
            else float(np.nanmedian(d[finite]))
    else:
        offset = float(np.nanmedian(d[finite]))
    return d - offset, offset


def sample_at_pixels(field, rows, cols):
    """Nearest-pixel samples of a 2-D field along a skeleton (safe bounds)."""
    f = np.asarray(field, np.float64)
    rr = np.clip(np.asarray(rows, int), 0, f.shape[0] - 1)
    cc = np.clip(np.asarray(cols, int), 0, f.shape[1] - 1)
    return f[rr, cc]


def interpret_depth(depth_m, in_band_fraction,
                    practical_min_m=0.8, practical_max_m=1.6,
                    min_in_band=0.5):
    """Judge whether a depth estimate is physically meaningful at all.

    Practical L-band imaging depth in dry sand is 0.25-0.5 skin depth, i.e.
    ~0.8-1.6 m (the project's own calibrated prior in
    state/memory/2_semantic_knowledge.json; Schaber 1986 quotes ~1.5 m).

    Round-10 finding (Kutch C049/C596): the L-only contrast that verified a
    feature can be ~6-7 dB while the L-S differential at the SAME footprint is
    only ~1 dB and mostly OUTSIDE the 3.5-9.5 dB penetration band. Inverting a
    sub-band differential just returns a number (0.19 m) that is below any
    practical radar imaging depth -- it is NOT a burial measurement, and must
    be labelled as such instead of being published as a depth.
    """
    if depth_m is None:
        return "NO_ESTIMATE"
    if in_band_fraction is not None and in_band_fraction < min_in_band:
        return "DIFFERENTIAL_OUTSIDE_PENETRATION_BAND"
    if depth_m < practical_min_m:
        return "BELOW_PRACTICAL_IMAGING_DEPTH"
    if depth_m > practical_max_m:
        return "ABOVE_MODEL_RANGE_UPPER_BOUND_ONLY"
    return "CONSISTENT_WITH_BURIAL"


def invert_feature(field_delta, rows, cols, skin_depth_m=SKIN_DEPTH_L_M):
    """Per-feature depth + physical-band accounting.

    Returns dict with:
      mean_abs_delta_db, median_abs_delta_db, depth_m (from the MEDIAN |delta|,
      robust to a few bright pixels), depth_iqr_m, in_band_fraction (share of
      sampled pixels inside 3.5-9.5 dB), n_pixels, status.
    """
    vals = sample_at_pixels(field_delta, rows, cols)
    vals = vals[np.isfinite(vals)]
    if vals.size == 0:
        return {"status": "NO_FINITE_SAMPLES", "depth_m": None,
                "n_pixels": 0, "in_band_fraction": None}
    a = np.abs(vals)
    med = float(np.median(a))
    q1, q3 = np.percentile(a, [25, 75])
    in_band = float(np.mean((a >= BAND_MIN_DB) & (a <= BAND_MAX_DB)))
    depth = float(invert_depth_m(med, skin_depth_m))
    return {
        "status": "OK",
        "mean_abs_delta_db": round(float(np.mean(a)), 3),
        "median_abs_delta_db": round(med, 3),
        "depth_m": round(depth, 2),
        "depth_iqr_m": [round(float(invert_depth_m(q1, skin_depth_m)), 2),
                        round(float(invert_depth_m(q3, skin_depth_m)), 2)],
        "in_band_fraction": round(in_band, 4),
        "interpretation": interpret_depth(depth, in_band),
        "n_pixels": int(vals.size),
        "physics": {
            "skin_depth_L_m": float(skin_depth_m),
            "two_way_db": TWO_WAY_DB,
            "band_db": [BAND_MIN_DB, BAND_MAX_DB],
            "assumptions": "homogeneous dry sand eps'=2.55 eps''=0.012; "
                           "S-band return treated as pure surface scatter; "
                           "idealized estimate, not a full inversion",
        },
    }
