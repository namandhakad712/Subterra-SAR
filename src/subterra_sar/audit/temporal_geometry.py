"""Cross-date geometric persistence for dual-band fusion candidates.

Round-9's temporal test compared per-pixel skeletons of the SAME L-only field
on two dates. The round-10 fusion produces a different object: candidate
POLYLINES of the L-S differential on two same-pass L+S dates (034 = 2026-11-04,
033 = 2026-10-23). Their background offsets are fitted independently, so a
per-pixel sign test across dates is invalid; what CAN be asked is whether the
SAME corridor is re-detected 12 days later.

This module answers exactly that: sample each candidate polyline at fixed
spacing and measure the share of samples lying within `tol_m` of a candidate
from the other date (projected to a common metric CRS).

Limitations are explicit: a high fraction means the differential structure is
spatially reproducible, NOT that the buried channel is confirmed; a low
fraction means the structure is not stable and the candidate stays unverified.
"""
from __future__ import annotations

import numpy as np


def _to_xy(coords, epsg):
    from pyproj import Transformer
    tr = Transformer.from_crs(4326, int(epsg), always_xy=True)
    xs, ys = tr.transform([c[0] for c in coords], [c[1] for c in coords])
    return np.column_stack([np.asarray(xs, float), np.asarray(ys, float)])


def sample_polyline(xy, spacing_m=100.0):
    """Resample a metric polyline at ~spacing_m arc length."""
    xy = np.asarray(xy, float)
    if xy.shape[0] < 2:
        return xy
    seg = np.hypot(*np.diff(xy, axis=0).T)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    total = float(s[-1])
    if total <= 0:
        return xy[:1]
    targets = np.arange(0.0, total + 1e-9, float(spacing_m))
    out = []
    for t in targets:
        j = int(np.searchsorted(s, t, side="right") - 1)
        j = min(max(j, 0), len(seg) - 1)
        f = 0.0 if seg[j] <= 0 else (t - s[j]) / seg[j]
        out.append(xy[j] + f * (xy[j + 1] - xy[j]))
    return np.asarray(out)


def distance_to_polylines(points, other_polylines_xy, spacing_m=50.0):
    """Min distance (m) from each point to the union of other polylines."""
    pts = np.asarray(points, float)
    cand = []
    for poly in other_polylines_xy:
        p = sample_polyline(np.asarray(poly, float), spacing_m=spacing_m)
        cand.append(p)
    if not cand:
        return np.full(len(pts), np.inf)
    ref = np.vstack(cand)
    d = np.full(len(pts), np.inf)
    for i in range(0, len(pts), 256):
        chunk = pts[i:i + 256]
        diff = chunk[:, None, :] - ref[None, :, :]
        d[i:i + 256] = np.sqrt((diff ** 2).sum(-1)).min(axis=1)
    return d


def persistence(prev_coords, next_polylines, epsg=32642, tol_m=100.0,
                spacing_m=100.0):
    """Share of the previous polyline lying within tol_m of any next polyline."""
    if not prev_coords or len(prev_coords) < 2:
        return {"status": "EMPTY_GEOMETRY", "overlap": None}
    xy = _to_xy(prev_coords, epsg)
    pts = sample_polyline(xy, spacing_m=spacing_m)
    others = [_to_xy(p, epsg) for p in next_polylines if p and len(p) > 1]
    if not others:
        return {"status": "NO_SECOND_DATE_CANDIDATES", "overlap": 0.0,
                "n_samples": int(len(pts))}
    d = distance_to_polylines(pts, others)
    overlap = float(np.mean(d <= float(tol_m)))
    return {
        "status": "OK",
        "overlap": round(overlap, 4),
        "n_samples": int(len(pts)),
        "median_distance_m": round(float(np.median(d)), 1),
        "p90_distance_m": round(float(np.percentile(d, 90)), 1),
    }


def verdict(overlap, persistent_min=0.6, partial_min=0.3):
    """Classify a geometric persistence value (no silent promotion)."""
    if overlap is None:
        return "NO_MEASURE"
    if overlap >= persistent_min:
        return "SPATIALLY_REPRODUCED"
    if overlap >= partial_min:
        return "PARTIALLY_REPRODUCED"
    return "NOT_REPRODUCED"


def compare_candidates(a_cands, b_cands, epsg=32642, tols=(100.0, 250.0),
                       spacing_m=100.0, persistent_min=0.6,
                       partial_min=0.3):
    """Compare two fusion-date candidate lists geometrically.

    a_cands/b_cands: dicts with `candidate_id` and `geometry_lonlat`.
    Returns {"a_to_b": [...], "b_to_a": [...], "summary": {...}} where each
    entry carries per-tolerance overlaps and a verdict at the primary (first)
    tolerance. This measures SPATIAL reproduction of the differential
    structure, not a per-pixel sign test.
    """
    a_polys = [c.get("geometry_lonlat") for c in a_cands]
    b_polys = [c.get("geometry_lonlat") for c in b_cands]

    def _rows(src, other_polys):
        rows = []
        for c in src:
            geom = c.get("geometry_lonlat")
            per = {}
            for tol in tols:
                r = persistence(geom, other_polys, epsg=epsg, tol_m=tol,
                                spacing_m=spacing_m)
                per[f"tol_{int(tol)}m"] = r
            primary = per[f"tol_{int(tols[0])}m"]
            rows.append({
                "candidate_id": c.get("candidate_id"),
                "length_km": c.get("length_km"),
                "sinuosity": c.get("sinuosity"),
                "overlap": primary.get("overlap"),
                "median_distance_m": primary.get("median_distance_m"),
                "verdict": verdict(primary.get("overlap"), persistent_min,
                                   partial_min),
                "by_tolerance": per,
            })
        return rows

    a_to_b = _rows(a_cands, b_polys)
    b_to_a = _rows(b_cands, a_polys)
    ov = [r["overlap"] for r in a_to_b if r["overlap"] is not None]
    summary = {
        "n_a": len(a_cands), "n_b": len(b_cands),
        "mean_overlap_a_to_b": round(float(np.mean(ov)), 4) if ov else None,
        "n_reproduced_a_to_b": sum(
            1 for r in a_to_b if r["verdict"] == "SPATIALLY_REPRODUCED"),
        "n_partial_a_to_b": sum(
            1 for r in a_to_b if r["verdict"] == "PARTIALLY_REPRODUCED"),
        "n_reproduced_b_to_a": sum(
            1 for r in b_to_a if r["verdict"] == "SPATIALLY_REPRODUCED"),
        "tolerances_m": [float(t) for t in tols],
        "primary_tolerance_m": float(tols[0]),
    }
    return {"a_to_b": a_to_b, "b_to_a": b_to_a, "summary": summary}
