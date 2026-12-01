"""Radiometry helpers: linear power <-> dB and robust MAD z-scores."""
import numpy as np

EPS = 1e-12


def lin_to_db(x):
    """Linear power to decibels (10*log10)."""
    return 10.0 * np.log10(np.clip(np.asarray(x, dtype=np.float64), EPS, None))


def db_to_lin(x):
    """Decibels to linear power."""
    return 10.0 ** (np.asarray(x, dtype=np.float64) / 10.0)


def robust_zscore(x, mask=None):
    """Robust spatial z-score via Median Absolute Deviation.

    Z(X) = (X - median(X)) / (1.4826 * MAD(X)); consistent with the master
    blueprint Section 2.2. A floor on the MAD keeps flat fields finite.

    Round-8 swath fix: ``mask`` (bool array) restricts BOTH the median and
    the MAD to valid pixels and returns NaN outside the mask -- swath-edge
    no-data garbage must never steal the statistics (the Thar 164_D_075
    diagonal swath boundary was polluting the z-scores and the 99.5th
    percentile Frangi threshold).
    """
    arr = np.asarray(x, dtype=np.float64)
    if mask is None:
        med = np.nanmedian(arr)
        mad = np.nanmedian(np.abs(arr - med))
        sigma = 1.4826 * mad
        if not np.isfinite(sigma) or sigma <= 0:
            sigma = 1e-6
        return (arr - med) / sigma
    m = np.asarray(mask, bool) & np.isfinite(arr)
    z = np.full(arr.shape, np.nan)
    if not m.any():
        return z
    vals = arr[m]
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med)))
    sigma = 1.4826 * mad
    if not np.isfinite(sigma) or sigma <= 0:
        sigma = 1e-6
    z[m] = (arr[m] - med) / sigma
    return z


def erode_valid_mask(valid, erosion_m, pixel_m=20.0):
    """Erode a valid-data mask inward by ``erosion_m`` (disk structuring).

    Round-8 swath fix: GCOV mosaic swath boundaries and frame edges
    contaminate a ~500 m fringe with resampling garbage -- the mask is
    eroded inward by 500 m (25 px at 20 m) before any percentile/MAD
    statistic is computed (surgical fix directive item 2).
    """
    from skimage.morphology import binary_erosion, disk
    px = max(int(round(float(erosion_m) / float(pixel_m))), 0)
    v = np.asarray(valid, bool)
    if px <= 0:
        return v.copy()
    return binary_erosion(v, disk(px))


def range_ramp_detrend(img, mask=None, degree=1, restore_median=True):
    """Remove a low-order 2-D polynomial surface (range ramp) from dB data.

    Round-8 Kutch fix: the 041_A_014 frame carries a SE moisture/incidence
    gradient; a degree-``degree`` polynomial surface is fitted (least
    squares, masked to valid pixels) and subtracted BEFORE Frangi
    filtering so the ridge-detection threshold is not stolen by the ramp.

    Round-9 Kutch plot fix (directive item 4): ``restore_median=True``
    re-adds the masked-input SCENE MEDIAN dB after the surface
    subtraction.  Without it the detrended scene is centred ~0 dB (the
    polynomial constant term removed the absolute baseline) and Panel (a)
    of the 300-DPI plate -- a fixed -28..-8 dB gray scale -- clipped SOLID
    WHITE.  All downstream statistics are shift-invariant (medians/
    MADs/local-contrast), so only the display baseline changes.
    Returns the detrended image (NaN outside the mask when a mask is
    given).
    """
    arr = np.asarray(img, dtype=np.float64)
    H, W = arr.shape
    m = (np.isfinite(arr) if mask is None
         else np.asarray(mask, bool) & np.isfinite(arr))
    out = np.full(arr.shape, np.nan)
    if m.sum() < 32:
        return out
    ys, xs = np.nonzero(m)
    vals = arr[ys, xs]
    med = float(np.median(vals)) if restore_median else 0.0
    terms = [np.ones_like(vals, dtype=np.float64)]
    if degree >= 1:
        terms += [xs, ys]
    if degree >= 2:
        terms += [xs * xs, xs * ys, ys * ys]
    A = np.stack(terms, axis=1)
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    yy, xx = np.mgrid[0:H, 0:W]
    pts = [np.ones((H, W))]
    if degree >= 1:
        pts += [xx, yy]
    if degree >= 2:
        pts += [xx * xx, xx * yy, yy * yy]
    surface = sum(c * p for c, p in zip(coef, pts))
    out[m] = arr[m] - surface[m] + med
    return out
