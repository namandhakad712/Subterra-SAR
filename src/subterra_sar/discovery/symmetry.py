"""Round-11 confound guards for the two-sided differential field.

Round 10 closed with 8 of 8 Gate-4 chips rejected, and one of them (C3031)
carried a textbook in-band +7.58 dB contrast while sitting on a scene-scale
``Delta-sigma`` gradient edge.  That is open rule R10M18: an amplitude band-pass
cannot tell a step edge from a buried channel, because the low-frequency
structure of the differential field is itself a ridge generator.

Three deterministic guards live here.  They are pure functions over arrays so
they can be unit-tested without any granule:

``mesoscale_highpass``
    ``delta_hp = delta - gaussian(delta, sigma=40 px)`` (800 m at 20 m/px).
    Removes swath/moisture ramps and the field-scale gradient that produced the
    round-10 artefacts.  NaN-aware (normalized convolution): a missing pixel
    never drags a background value towards zero.

``shoulder_asymmetry_db``
    Sample the differential at +/-160 m normal to the smoothed trunk.  A buried
    channel is a local anomaly: both shoulders sit on the same background.  A
    step edge gives one shoulder on the bright plateau and the other in the dark
    basin, so ``|median(left) - median(right)|`` is large.  The guard rejects
    > 2.0 dB.

``prune_barbs`` / ``aspect_ratio``
    A "centipede" skeleton (lateral spurs < 200 m) inflates path length and
    bends the trunk; barbs are pruned before the geometry gates.  A closed
    interdune clay pan is a compact blob rather than a reach, so an aspect ratio
    (length / width) below 3.0 is rejected as a depression.
"""
from __future__ import annotations

import numpy as np

__all__ = [
    "mesoscale_highpass",
    "prune_barbs",
    "shoulder_asymmetry_db",
    "normal_profile_prominence_db",
    "aspect_ratio",
    "footprint_aspect",
    "is_closed_depression",
]

_NEIGHBOURS8 = ((-1, -1), (-1, 0), (-1, 1), (0, -1),
                (0, 1), (1, -1), (1, 0), (1, 1))


def mesoscale_highpass(field_db, valid_mask=None, sigma_px=40.0,
                       mode="nearest"):
    """Subtract the mesoscale (>= 800 m) background from a dB field.

    ``gaussian_filter`` is applied as a normalized convolution, so NaN /
    masked pixels are excluded from the background instead of being treated
    as 0 dB (which would tilt every background towards the swath edge).

    Returns ``(highpassed, background)``; both carry NaN where invalid.
    """
    img = np.asarray(field_db, dtype=np.float64)
    if img.ndim != 2:  # pragma: no cover - defensive
        raise ValueError(f"expected a 2-D field, got shape {img.shape}")
    finite = np.isfinite(img)
    mask = finite if valid_mask is None else (np.asarray(valid_mask, bool)
                                              & finite)
    if not mask.any():
        nan = np.full(img.shape, np.nan, dtype=np.float64)
        return nan.copy(), nan

    from scipy.ndimage import gaussian_filter

    sigma = float(sigma_px)
    if sigma <= 0:  # pragma: no cover - defensive
        raise ValueError("sigma_px must be > 0")
    weight = mask.astype(np.float64)
    num = gaussian_filter(np.where(mask, img, 0.0), sigma=sigma, mode=mode)
    den = gaussian_filter(weight, sigma=sigma, mode=mode)
    bg = np.divide(num, den, out=np.full_like(num, np.nan),
                   where=den > 1e-9)
    hp = np.where(mask, img - bg, np.nan)
    return hp, bg


def _skeleton_neighbours(skel, r, c):
    H, W = skel.shape
    out = []
    for dr, dc in _NEIGHBOURS8:
        rr, cc = r + dr, c + dc
        if 0 <= rr < H and 0 <= cc < W and skel[rr, cc]:
            out.append((rr, cc))
    return out


def prune_barbs(skel, pixel_size_m, min_len_m=200.0, max_iter=12):
    """Delete skeleton spurs shorter than ``min_len_m``; returns (skel, n_px).

    An endpoint is walked until the next junction (or until the walk exceeds
    ``min_len_m``).  Walks that terminate short of the threshold are lateral
    barbs centred on the "centipede" skeleton and are deleted.  Repeat until no
    barb is found, so chains of short spurs are fully cleaned.
    """
    s = np.asarray(skel, bool).copy()
    min_px = max(int(round(float(min_len_m) / float(pixel_size_m))), 1)
    removed = 0
    for _ in range(int(max_iter)):
        rows, cols = np.nonzero(s)
        if rows.size == 0:
            break
        changed = False
        for r, c in zip(rows, cols):
            if not s[r, c]:
                continue
            if len(_skeleton_neighbours(s, r, c)) != 1:
                continue                      # not an endpoint
            path = [(int(r), int(c))]
            prev, cur = None, (int(r), int(c))
            while len(path) <= min_px:
                nxt = [p for p in _skeleton_neighbours(s, *cur) if p != prev]
                if len(nxt) != 1:
                    break                     # junction or dead end
                prev, cur = cur, nxt[0]
                path.append(cur)
            if len(path) <= min_px:
                for p in path:
                    s[p] = False
                removed += len(path)
                changed = True
        if not changed:
            break
    return s, int(removed)


def _sample(img, rows, cols, fill=0.0):
    """Bilinear sample; returns (values, valid) with validity from finite img."""
    from scipy.ndimage import map_coordinates

    finite = np.isfinite(img)
    vals = map_coordinates(np.where(finite, img, fill),
                           [np.asarray(rows, float), np.asarray(cols, float)],
                           order=1, mode="nearest")
    ok = map_coordinates(finite.astype(np.float64),
                         [np.asarray(rows, float), np.asarray(cols, float)],
                         order=1, mode="nearest") > 0.5
    return vals, ok


def _smooth_centerline(pts, window=5):
    pts = np.asarray(pts, dtype=np.float64)
    if len(pts) < window or window < 3:
        return pts
    k = np.ones(int(window)) / float(window)
    pad = int(window) // 2
    padded = np.vstack([np.repeat(pts[:1], pad, axis=0), pts,
                        np.repeat(pts[-1:], pad, axis=0)])
    out = np.column_stack([
        np.convolve(padded[:, 0], k, mode="valid"),
        np.convolve(padded[:, 1], k, mode="valid"),
    ])
    return out


def shoulder_asymmetry_db(field_db, centers_rc, pixel_m=20.0, offset_m=160.0,
                          half_span_px=1, min_samples=4):
    """Median differential on the left vs right shoulder of the trunk.

    ``centers_rc`` are (row, col) trunk points (skeleton coordinates, in
    order).  The trunk is smoothed, and each sample point is offset by
    ``+/-offset_m`` along the local normal.  Three samples across a
    ``half_span_px`` window per side keep a single speckle pixel from deciding
    the verdict.

    Returns a dict with ``left_db``, ``right_db``, ``asym_db`` and
    ``n_samples``.  ``asym_db`` is NaN when there are too few valid samples,
    which the caller must treat as UNKNOWN (not as a pass).
    """
    img = np.asarray(field_db, dtype=np.float64)
    pts = np.asarray(centers_rc, dtype=np.float64)
    out = {"left_db": float("nan"), "right_db": float("nan"),
           "asym_db": float("nan"), "n_samples": 0,
           "offset_m": float(offset_m)}
    if pts.ndim != 2 or pts.shape[0] < 3:
        return out
    if not np.isfinite(img).any():
        return out

    sm = _smooth_centerline(pts)
    # tangent from central differences on the smoothed trunk
    d = np.gradient(sm, axis=0)
    norm = np.hypot(d[:, 0], d[:, 1])
    good = norm > 1e-9
    if good.sum() < 3:
        return out
    d = d[good] / norm[good, None]
    sm = sm[good]
    # normal in (row, col) space: (-dy, dx) of the (r, c) tangent
    unit = np.column_stack([-d[:, 1], d[:, 0]])
    offset_px = float(offset_m) / float(pixel_m)

    span = np.arange(-int(half_span_px), int(half_span_px) + 1, dtype=np.float64)
    left_vals, right_vals = [], []
    for s in span:
        off = unit * (offset_px + s)
        lv, lok = _sample(img, sm[:, 0] + off[:, 0], sm[:, 1] + off[:, 1])
        rv, rok = _sample(img, sm[:, 0] - off[:, 0], sm[:, 1] - off[:, 1])
        left_vals.append(lv[lok])
        right_vals.append(rv[rok])
    left = np.concatenate(left_vals) if left_vals else np.array([])
    right = np.concatenate(right_vals) if right_vals else np.array([])
    left = left[np.isfinite(left)]
    right = right[np.isfinite(right)]
    out["n_samples"] = int(min(left.size, right.size))
    if left.size < int(min_samples) or right.size < int(min_samples):
        return out
    out["left_db"] = float(np.median(left))
    out["right_db"] = float(np.median(right))
    out["asym_db"] = float(abs(out["left_db"] - out["right_db"]))
    return out


def normal_profile_prominence_db(field_db, centers_rc, pixel_m=20.0,
                                 offset_m=160.0, station_m=50.0,
                                 half_span_px=1, min_stations=8):
    """1-D normal-profile prominence along a trunk (R12).

    Round 11's bilateral shoulder gate asked the two banks to be EQUAL -- and
    the Wadi Howar control showed real dune-field channels have asymmetric
    banks (2/4 recovered).  This gate asks the right question instead: is the
    centerline a true local EXTREMUM that beats BOTH shoulders?

      * bright (RR-2): center - max(left, right) >= threshold
      * dark   (RR-1): min(left, right) - center >= threshold

    A monotonic step edge fails by construction: its center sits BETWEEN the
    two shoulders, so neither inequality holds, no matter which way the edge
    slopes or how bright one bank is.

    Sampling is at ``station_m`` spacing along the smoothed trunk, three
    samples across a ``half_span_px`` window per shoulder.  Returns the signed
    per-station values plus the median prominence (the gate statistic), the
    fraction of stations that are extrema, and the polarity split.
    """
    img = np.asarray(field_db, dtype=np.float64)
    out = {
        "median_prominence_db": float("nan"),
        "mean_prominence_db": float("nan"),
        "center_db": float("nan"),
        "left_db": float("nan"),
        "right_db": float("nan"),
        "n_stations": 0,
        "extrema_fraction": 0.0,
        "polarity": "UNKNOWN",
        "offset_m": float(offset_m),
        "station_m": float(station_m),
    }
    pts = np.asarray(centers_rc, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[0] < 3 or not np.isfinite(img).any():
        return out

    sm = _smooth_centerline(pts)
    # resample at station_m spacing along the smoothed trunk (pixel units)
    step_px = max(float(station_m) / float(pixel_m), 1.0)
    d = np.diff(sm, axis=0)
    seg = np.hypot(d[:, 0], d[:, 1])
    keep = np.concatenate([[True], seg > 0])
    sm = sm[keep]
    if sm.shape[0] < 3:
        return out
    d = np.diff(sm, axis=0)
    seg = np.hypot(d[:, 0], d[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    n = int(np.floor(cum[-1] / step_px)) + 1
    if n < int(min_stations):
        return out
    targets = np.linspace(0.0, cum[-1], n)
    rows = np.interp(targets, cum, sm[:, 0])
    cols = np.interp(targets, cum, sm[:, 1])

    # local tangent from the resampled trunk
    tang = np.gradient(np.column_stack([rows, cols]), axis=0)
    norm = np.hypot(tang[:, 0], tang[:, 1])
    good = norm > 1e-9
    if good.sum() < 3:
        return out
    tang = tang[good] / norm[good, None]
    rows, cols = rows[good], cols[good]
    unit = np.column_stack([-tang[:, 1], tang[:, 0]]) * (float(offset_m)
                                                         / float(pixel_m))

    centers, lefts, rights = [], [], []
    for s in range(-int(half_span_px), int(half_span_px) + 1):
        off = unit * (1.0 + s / max(float(offset_m) / float(pixel_m), 1.0))
        cv, cok = _sample(img, rows, cols)
        lv, lok = _sample(img, rows + off[:, 0], cols + off[:, 1])
        rv, rok = _sample(img, rows - off[:, 0], cols - off[:, 1])
        ok = cok & lok & rok
        centers.append(cv[ok])
        lefts.append(lv[ok])
        rights.append(rv[ok])
    if not centers:
        return out
    c = np.concatenate(centers)
    l = np.concatenate(lefts)
    r = np.concatenate(rights)
    fin = np.isfinite(c) & np.isfinite(l) & np.isfinite(r)
    c, l, r = c[fin], l[fin], r[fin]
    if c.size < int(min_stations):
        return out

    bright = c - np.maximum(l, r)
    dark = np.minimum(l, r) - c
    is_extremum = (bright > 0) | (dark > 0)
    prominence = np.where(bright > dark, bright, dark)  # signed: <0 = on a slope
    out.update({
        "median_prominence_db": float(np.median(prominence)),
        "mean_prominence_db": float(np.mean(prominence)),
        "center_db": float(np.median(c)),
        "left_db": float(np.median(l)),
        "right_db": float(np.median(r)),
        "n_stations": int(c.size),
        "extrema_fraction": float(is_extremum.mean()),
        "polarity": ("BRIGHT_RR2" if np.median(bright) >= np.median(dark)
                     else "DARK_RR1"),
        "shoulder_gap_db": float(np.median(np.abs(l - r))),
    })
    return out


def aspect_ratio(length_m, width_m, eps=1e-9):
    """Length / width of a candidate footprint (dimensionless)."""
    return float(length_m) / max(float(width_m), float(eps))


def footprint_aspect(length_m, area_m2, eps=1.0):
    """Shape aspect of the FILLED footprint: length^2 / area.

    The skeleton-based width underestimates a compact blob (its skeleton still
    looks like a short line), so the depression test uses the footprint area
    instead: a 2.1 km x 0.5 km reach gives 4.2, a 0.6 x 0.6 km pan gives 1.0.
    """
    return float(length_m) ** 2 / max(float(area_m2), float(eps))


def is_closed_depression(length_m, width_m, min_aspect=3.0):
    """True when the footprint is a compact blob (clay pan / interdune hollow).

    A reach is long and narrow (aspect >= 3); a closed depression is round or
    oval.  Callers use this before accepting a candidate so a pan that happens
    to carry an in-band contrast cannot be mined as a channel.

    For a filled footprint prefer :func:`footprint_aspect` (length^2 / area),
    which does not depend on the skeleton's width estimate.
    """
    return aspect_ratio(length_m, width_m) < float(min_aspect)
