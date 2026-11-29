"""Refined Lee polarimetric speckle filter (master blueprint Section 4.1 Step 2).

Implementation notes (documented deviation):
The classic Refined Lee (Lee et al., 1999) selects the most homogeneous
edge-aligned directional sub-window of a 5x5 kernel and applies Lee
weighting. In strictly homogeneous speckle, taking the *minimum-variance*
span as the local mean introduces a small negative bias (variance-mean
coupling of gamma-distributed speckle). Because the blueprint requires mean
radiometric power preservation within +/-2%, this implementation:

  * computes 4 unique directional spans (8 directions, axis-degenerate) of
    the 5x5 window and selects the minimum-variance span (edge alignment),
  * uses an edge indicator (max/min span-variance ratio) to blend between
    the full-window mean (homogeneous -> unbiased) and the selected span
    mean (edge -> boundary preservation),
  * applies the standard Refined Lee weighting
    k = (ci^2 - cu^2) / (ci^2 * (1 + cu^2)) with cu^2 = 1/ENL.
"""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

# 4 unique span axes: horizontal, vertical, two diagonals (8 directions).
_SPAN_DIRECTIONS = ((0, 1), (1, 0), (1, 1), (1, -1))


def _directional_span_stats(img, window):
    half = window // 2
    h, w = img.shape
    padded = np.pad(img, half, mode="reflect")
    n = 2 * half + 1
    means, variances = [], []
    for dr, dc in _SPAN_DIRECTIONS:
        acc = np.zeros((h, w), dtype=np.float64)
        acc2 = np.zeros((h, w), dtype=np.float64)
        for k in range(-half, half + 1):
            v = padded[half + k * dr: half + k * dr + h,
                       half + k * dc: half + k * dc + w]
            acc += v
            acc2 += v * v
        mean = acc / n
        var = np.maximum(acc2 / n - mean * mean, 0.0)
        means.append(mean)
        variances.append(var)
    return np.stack(means), np.stack(variances)


def refined_lee(image, window=5, enl=16.0, guide=None,
                edge_ratio_threshold=1.8):
    """Edge-aligned Refined Lee speckle filter for one intensity channel.

    Parameters
    ----------
    image : 2-D array, linear power (positive).
    window : odd kernel size (blueprint: 5).
    enl : equivalent number of looks (NISAR GCOV multilook).
    guide : optional 2-D array used ONLY for edge-direction selection (e.g.
        the polarimetric span when filtering each channel coherently). Local
        mean/variance estimates always come from ``image`` itself.

    Implementation notes (documented deviation):
    The classic Refined Lee (Lee et al., 1999) selects the most homogeneous
    edge-aligned directional sub-window of a 5x5 kernel and applies Lee
    weighting. In strictly homogeneous speckle, using the minimum-variance
    span as the local mean introduces a small negative bias (variance-mean
    coupling of gamma-distributed speckle). Because the blueprint requires
    mean radiometric power preservation within +/-2%, this implementation
    blends between the full-window mean (homogeneous -> unbiased) and the
    selected span mean (edge -> boundary preservation) via an edge indicator
    (max/min span-variance ratio), then applies the standard weighting
    k = (ci^2 - cu^2) / (ci^2 * (1 + cu^2)) with cu^2 = 1/ENL.
    """
    x = np.asarray(image, dtype=np.float64)
    if x.ndim != 2:
        raise ValueError("refined_lee expects a 2-D array")
    if window % 2 == 0 or window < 3:
        raise ValueError("window must be odd and >= 3")
    g = x if guide is None else np.asarray(guide, dtype=np.float64)
    if g.shape != x.shape:
        raise ValueError("guide must match image shape")

    half = window // 2

    # --- image statistics (always from the channel being filtered) --------
    xp = np.pad(x, half, mode="reflect")
    win = sliding_window_view(xp, (window, window))
    w_mean = win.mean(axis=(2, 3))
    w_var = win.var(axis=(2, 3))
    xs_mean, xs_var = _directional_span_stats(x, window)

    # --- edge direction selection (from the guide when provided) ----------
    if guide is None:
        sel_var = xs_var
    else:
        sel_var = _directional_span_stats(g, window)[1]
    best = np.argmin(sel_var, axis=0)
    rr, cc = np.indices(best.shape)
    v_max = sel_var.max(axis=0)
    v_min = np.maximum(sel_var.min(axis=0), 1e-30)
    edge = (v_max / v_min) > edge_ratio_threshold

    m_span = xs_mean[best, rr, cc]
    v_span = xs_var[best, rr, cc]
    m_use = np.where(edge, m_span, w_mean)
    v_use = np.where(edge, v_span, w_var)

    cu2 = 1.0 / float(enl)
    m_safe = np.maximum(m_use, 1e-30)
    ci2 = v_use / (m_safe * m_safe)
    k = np.clip((ci2 - cu2) / (ci2 * (1.0 + cu2) + 1e-30), 0.0, 1.0)
    out = m_use + k * (x - m_use)
    return out.astype(np.float32)
