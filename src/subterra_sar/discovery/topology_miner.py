"""Agent 3 -- Vector & Topology Miner.

Multi-scale Frangi vesselness -> percentile threshold -> morphological closing
-> 1-px skeletons -> networkx spatial graphs -> spur pruning -> geometric
candidate metrics (path length, sinuosity, width, subsurface contrast).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, label

try:
    import networkx as nx
except ImportError as exc:  # pragma: no cover
    raise ImportError("networkx is required: pip install networkx") from exc

try:
    from skimage.filters import frangi
    from skimage.morphology import disk, skeletonize
    _HAVE_SKIMAGE = True
except Exception:  # pragma: no cover
    _HAVE_SKIMAGE = False

_EIGHT = np.ones((3, 3), dtype=int)  # 8-connectivity
_OFFSETS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Candidate:
    component_id: int
    candidate_id: str
    skel_rows: np.ndarray
    skel_cols: np.ndarray
    mask: np.ndarray                 # full-size component footprint (bool)
    skeleton: np.ndarray             # full-size component skeleton (bool)
    length_km: float                 # longest traversed path
    total_path_km: float             # total skeleton path (spur metric)
    sinuosity: float
    mean_delta_db: float
    mean_d_vol: float
    width_m: float
    width_cv: float
    azimuth_deg: float
    polyline_xy: list                # metric-frame [(x, y), ...]
    path_px: list = field(default_factory=list)

    def to_dict(self):
        return {
            "candidate_id": str(self.candidate_id),
            "component_id": int(self.component_id),
            "length_km": float(round(self.length_km, 3)),
            "total_path_km": float(round(self.total_path_km, 3)),
            "sinuosity": float(round(self.sinuosity, 4)),
            "mean_delta_sigma_sub_db": float(round(self.mean_delta_db, 2)),
            "mean_d_vol": float(round(self.mean_d_vol, 4)),
            "width_m": float(round(self.width_m, 1)),
            "width_cv": float(round(self.width_cv, 4)),
            "azimuth_deg": float(round(self.azimuth_deg, 1)),
        }


# ---------------------------------------------------------------------------
def _skeleton_graph(skel_rows, skel_cols):
    """8-connected pixel graph; edge weight = 1 or sqrt(2) pixels."""
    index = {(int(r), int(c)): i
             for i, (r, c) in enumerate(zip(skel_rows, skel_cols))}
    g = nx.Graph()
    g.add_nodes_from(range(len(skel_rows)))
    for i, (r, c) in enumerate(zip(skel_rows, skel_cols)):
        for dr, dc in _OFFSETS:
            j = index.get((int(r) + dr, int(c) + dc))
            if j is not None and j > i:
                g.add_edge(i, j, weight=(2 ** 0.5) if (dr and dc) else 1.0)
    return g


def _bfs_farthest(g, start):
    """BFS with accumulated edge weight; returns (farthest, dist, prev)."""
    from collections import deque
    dist = {start: 0.0}
    prev = {start: None}
    dq = deque([start])
    while dq:
        u = dq.popleft()
        for v in g.neighbors(u):
            if v not in dist:
                dist[v] = dist[u] + g.edges[u, v]["weight"]
                prev[v] = u
                dq.append(v)
    far = max(dist, key=dist.get)
    return far, dist[far], prev


def _longest_path(g):
    """Double-BFS graph diameter (exact for tree-like skeletons)."""
    if len(g) == 0:
        return [], 0.0
    start = next(iter(g.nodes()))
    far, _, _ = _bfs_farthest(g, start)
    other, total, prev = _bfs_farthest(g, far)
    path = []
    node = other
    while node is not None:
        path.append(node)
        node = prev[node]
    return path, total


def run_detection(s_anom, delta_db, d_vol, pixel_size_m,
                  percentile=99.5, sigmas=(1, 2, 4, 8), closing_radius=2,
                  min_skeleton_path_km=1.5, min_candidate_length_km=2.0,
                  min_contrast_db=4.0, max_sinuosity=2.8,
                  geo=None, prefix="TGT"):
    """Full Agent 3 mining chain. Returns candidates + diagnostics.

    geo = {"x0", "y_top"} anchors the metric (north-up) frame; if omitted a
    local metric frame anchored at (0, rows*pixel_size_m) is used.
    """
    if not _HAVE_SKIMAGE:  # pragma: no cover
        raise ImportError("scikit-image is required for Frangi/skeletonize")
    s_anom = np.asarray(s_anom, dtype=np.float64)
    rows, cols = s_anom.shape

    # Frangi on a positively-normalized copy (percentile thresholding makes
    # the absolute scale irrelevant; normalization keeps Hessian sane).
    scale = np.nanpercentile(s_anom, 99.9)
    if not np.isfinite(scale) or scale <= 0:
        scale = 1.0
    resp = frangi(np.clip(s_anom / scale, 0.0, None),
                  sigmas=list(sigmas), black_ridges=False)
    thr = np.percentile(resp, percentile)
    mask = resp > thr
    if closing_radius > 0:
        mask = binary_dilation(mask, structure=disk(closing_radius))
        mask = _binary_erosion(mask, closing_radius)

    labeled, n_comp = label(mask, structure=_EIGHT)
    skel_all = skeletonize(mask)

    x0 = 0.0 if geo is None else float(geo["x0"])
    y_top = rows * pixel_size_m if geo is None else float(geo["y_top"])

    def to_xy(r, c):
        return (x0 + (c + 0.5) * pixel_size_m,
                y_top - (r + 0.5) * pixel_size_m)

    candidates: list[Candidate] = []
    skeleton_buffered: dict[int, np.ndarray] = {}
    skeleton_buffer_radius: dict[int, int] = {}
    prefilter_rejections: list[dict] = []
    raw_components = 0

    for comp_id in range(1, n_comp + 1):
        comp_mask = labeled == comp_id
        if comp_mask.sum() < 20:
            continue
        raw_components += 1
        skel = skel_all & comp_mask
        sr, sc = np.nonzero(skel)
        if sr.size < 2:
            continue
        g = _skeleton_graph(sr, sc)
        total_px = float(sum(d["weight"] for _, _, d in g.edges(data=True)))
        total_km = total_px * pixel_size_m / 1000.0
        if total_km < min_skeleton_path_km:
            prefilter_rejections.append({
                "stage": "PRE_FILTER", "code": "SPUR_LT_%.1fKM" % min_skeleton_path_km,
                "candidate_id": f"{prefix}-C{comp_id:03d}",
                "metrics": {"total_path_km": round(total_km, 3)}, "utc": utc_now(),
            })
            continue

        path_nodes, longest_px = _longest_path(g)
        length_km = longest_px * pixel_size_m / 1000.0
        pts = [to_xy(sr[n], sc[n]) for n in path_nodes]
        (xa, ya), (xb, yb) = pts[0], pts[-1]
        euclid = float(np.hypot(xb - xa, yb - ya))
        sinuosity = (longest_px * pixel_size_m / euclid) if euclid > 0 else 99.0

        dist = distance_transform_edt(comp_mask)
        half_w = float(dist[sr, sc].mean())
        width_m = 2.0 * half_w * pixel_size_m
        width_cv = float(dist[sr, sc].std() / max(half_w, 1e-9))
        mean_delta = float(delta_db[sr, sc].mean())
        mean_dvol = float(d_vol[sr, sc].mean())
        azimuth = float(np.degrees(np.arctan2(xb - xa, yb - ya)) % 180.0)

        cid = f"{prefix}-C{comp_id:03d}"
        cand = Candidate(
            component_id=comp_id, candidate_id=cid,
            skel_rows=sr, skel_cols=sc, mask=comp_mask, skeleton=skel,
            length_km=length_km, total_path_km=total_km, sinuosity=sinuosity,
            mean_delta_db=mean_delta, mean_d_vol=mean_dvol,
            width_m=width_m, width_cv=width_cv, azimuth_deg=azimuth,
            polyline_xy=pts, path_px=[(int(sr[n]), int(sc[n])) for n in path_nodes],
        )

        if length_km < min_candidate_length_km:
            prefilter_rejections.append({
                "stage": "PRE_FILTER", "code": "LENGTH_LT_%.1fKM" % min_candidate_length_km,
                "candidate_id": cid,
                "metrics": {"length_km": round(length_km, 3)}, "utc": utc_now(),
            })
            continue
        if mean_delta < min_contrast_db:
            prefilter_rejections.append({
                "stage": "PRE_FILTER", "code": "CONTRAST_LT_%.0fDB" % min_contrast_db,
                "candidate_id": cid,
                "metrics": {"mean_delta_db": round(mean_delta, 2)}, "utc": utc_now(),
            })
            continue
        if sinuosity > max_sinuosity:
            prefilter_rejections.append({
                "stage": "PRE_FILTER", "code": "SINUOSITY_GT_%.1f" % max_sinuosity,
                "candidate_id": cid,
                "metrics": {"sinuosity": round(sinuosity, 3)}, "utc": utc_now(),
            })
            continue

        candidates.append(cand)
        # Buffer by estimated half-width (+1 px registration tolerance) for
        # footprint-level IoU comparisons.
        radius = max(1, int(np.ceil(half_w)) + 1)
        skeleton_buffered[comp_id] = binary_dilation(skel, structure=disk(radius))
        skeleton_buffer_radius[comp_id] = int(radius)

    return {
        "candidates": candidates,
        "skeleton_buffered": skeleton_buffered,
        "skeleton_buffer_radius": skeleton_buffer_radius,
        "frangi_response": resp,
        "threshold_mask": mask,
        "skeleton": skel_all,
        "raw_components": raw_components,
        "prefilter_rejections": prefilter_rejections,
        "threshold_value": float(thr),
        "percentile": percentile,
    }


def _binary_erosion(mask, radius):
    from scipy.ndimage import binary_erosion
    return binary_erosion(mask, structure=disk(radius), border_value=1)


def candidates_to_geojson(candidates, to_lonlat, extra_props=None):
    """RFC 7946 FeatureCollection of candidate centerlines."""
    features = []
    for cand in candidates:
        coords = to_lonlat(cand.polyline_xy)
        props = cand.to_dict()
        if extra_props:
            props.update(extra_props(cand))
        features.append({
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": coords},
            "properties": props,
        })
    return {"type": "FeatureCollection", "features": features}
