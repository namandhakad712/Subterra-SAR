"""Agent 3 -- Vector & Topology Miner.

Multi-scale Frangi vesselness -> percentile threshold -> morphological closing
-> 1-px skeletons -> networkx spatial graphs -> spur pruning -> geometric
candidate metrics (path length, sinuosity, width, subsurface contrast).

Round-9 natural-river geometry gates (directive item 3): a buried
paleochannel is a fluvial feature, so straight-line anthropogenic
infrastructure (border fences, IGNP canal linings, salt-works bunds,
road culverts) is rejected deterministically:
  * min_sinuosity = 1.15 (up from 1.02 -- the round-8 Kutch catalog
    entries at SI 1.016/1.019 were ruler-straight embankment segments),
  * non-zero curvature variance along the skeleton (a river meanders;
    a fence/canal/bund has ~zero heading-change variance and
    ~zero perpendicular deviation from its best-fit straight line).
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
    # round-9 Gate-1/Geometry audit metrics (natural-river discrimination)
    curvature_std_deg: float = 0.0
    rms_perp_dev_m: float = 0.0
    max_perp_dev_m: float = 0.0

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
            "curvature_std_deg": float(round(self.curvature_std_deg, 4)),
            "rms_perp_dev_m": float(round(self.rms_perp_dev_m, 1)),
            "max_perp_dev_m": float(round(self.max_perp_dev_m, 1)),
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


def _endpoint_bearing(skel, r, c, chain_px=5):
    """Local chain bearing (unit vector) walking INTO the component.

    Robust to skeleton spurs: instead of a greedy first-neighbour walk
    (which wanders onto short side-branches), a BFS from the endpoint
    finds the FARTHEST pixel within 2*chain_px steps -- always along the
    main chain (spurs are shorter) -- and its direction is returned.
    ``skel`` is any object with .get((r, c), default) membership semantics.
    """
    from collections import deque
    start = (r, c)
    dist = {start: 0}
    q = deque([start])
    far, far_d = start, 0
    while q:
        cur = q.popleft()
        if dist[cur] >= 2 * max(chain_px, 1):
            continue
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if not dr and not dc:
                    continue
                nxt = (cur[0] + dr, cur[1] + dc)
                if nxt in dist:
                    continue
                if not skel.get(nxt, False):
                    continue
                dist[nxt] = dist[cur] + 1
                if dist[nxt] > far_d:
                    far, far_d = nxt, dist[nxt]
                q.append(nxt)
    if far == start:
        return None
    v = np.array([far[0] - r, far[1] - c], float)
    n = np.hypot(*v)
    return v / n if n > 0 else None


def _bridge_collinear_components(mask, skel, labeled, pixel_size_m,
                                 gap_m=250.0, bearing_deg=20.0,
                                 chain_px=5):
    """Link collinear skeleton endpoints across dune gaps (round-8).

    Round-8 directive item 4: a ~50 km sinuous channel segmented by
    transverse-dune crossings was being discarded as sub-2-km fragments.
    Two components are bridged when their nearest endpoint pair is
    <= gap_m apart AND the bridge vector aligns within bearing_deg with
    BOTH endpoints' local chain bearings (a true collinear continuation).
    Bridge pixels are drawn into mask + skeleton, then relabelled;
    returns (mask, skel, labeled, n_comp, n_bridges).
    """
    from scipy.ndimage import label as ndlabel
    from skimage.draw import line as draw_line

    gap_px = float(gap_m) / float(pixel_size_m)
    cos_tol = np.cos(np.deg2rad(float(bearing_deg)))
    skel_set = {(int(r), int(c)) for r, c in zip(*np.nonzero(skel))}

    comps = {}
    rr, cc = np.nonzero(skel)
    for r, c in zip(rr.tolist(), cc.tolist()):
        comps.setdefault(int(labeled[r, c]), []).append((r, c))
    endpoints = {}
    for lab, pixels in comps.items():
        sk = {(r, c) for r, c in pixels}
        ends = []
        for (r, c) in pixels:
            nb = sum(1 for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                     if (dr or dc) and (r + dr, c + dc) in sk)
            if nb == 1:
                ends.append((r, c))
        endpoints[lab] = ends

    n_lab = len(comps)
    if n_lab < 2:
        return mask, skel, labeled, n_lab, 0

    parent = {lab: lab for lab in comps}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    bridges = []
    labs = sorted(comps)
    for i, la in enumerate(labs):
        for lb in labs[i + 1:]:
            best = None
            for (ra, ca) in endpoints.get(la, []):
                for (rb, cb) in endpoints.get(lb, []):
                    d = np.hypot(rb - ra, cb - ca)
                    if d <= gap_px and (best is None or d < best[0]):
                        best = (d, ra, ca, rb, cb)
            if best is None:
                continue
            _, ra, ca, rb, cb = best
            # local chain bearings via a lightweight dict-view of skel
            class _SkelView:
                def get(self, p, default=None):
                    return default if p not in skel_set else True
            sv = _SkelView()
            u_ab = np.array([rb - ra, cb - ca], float)
            n_ab = np.hypot(*u_ab)
            if n_ab == 0:
                continue
            u_ab /= n_ab
            ba = _endpoint_bearing(sv, ra, ca, chain_px)
            bb = _endpoint_bearing(sv, rb, cb, chain_px)
            if ba is None or bb is None:
                continue
            # Collinear continuation: the bridge vector aligns with the
            # endpoints' OUTWARD directions (= opposite of the inward
            # chain bearings at A, aligned with B's inward bearing, since
            # the bearings walk INTO their own components):
            #   u_ab opposes A's inward bearing,
            #   u_ab aligns with B's inward bearing.
            if (float(np.dot(u_ab, ba)) > -cos_tol
                    or float(np.dot(u_ab, bb)) < cos_tol):
                continue
            union(la, lb)
            bridges.append((ra, ca, rb, cb))

    if not bridges:
        return mask, skel, labeled, n_lab, 0

    mask = mask.copy()
    skel = skel.copy()
    for (ra, ca, rb, cb) in bridges:
        rr, cc = draw_line(ra, ca, rb, cb)
        mask[rr, cc] = True
        skel[rr, cc] = True
        skel_set.update(zip(rr.tolist(), cc.tolist()))
    labeled, n_comp = ndlabel(mask, structure=np.ones((3, 3)))
    # keep skeleton consistent with the relabelled mask
    skel = skel & mask
    return mask, skel, labeled, n_comp, len(bridges)


def longest_path_geometry(pts, station_m=100.0):
    """Natural-river geometry metrics along a metric-frame longest path.

    Round-9 Gate-1/Geometry audit metrics (directive item 3):
      sinuosity          = path_length / end-to-end chord
      curvature_std_deg  = std of heading changes between consecutive
                           ~station_m stations (a meandering river
                           varies; a fence/canal/bund is ~constant)
      rms/max_perp_dev_m = perpendicular deviation from the total-least-
                           squares (PCA) best-fit straight line (a ruler-
                           straight digitization deviates < ~1 pixel)
    """
    p = np.asarray(pts, dtype=np.float64)
    if p.shape[0] < 3:
        return {"sinuosity": 1.0, "curvature_std_deg": 0.0,
                "rms_perp_dev_m": 0.0, "max_perp_dev_m": 0.0}
    seg = np.hypot(*(p[1:] - p[:-1]).T)
    path = float(seg.sum())
    chord = float(np.hypot(*(p[-1] - p[0])))
    sinuosity = path / chord if chord > 0 else 1.0
    # station the path at ~station_m intervals for heading changes
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    n_station = max(int(path // station_m), 2)
    targets = np.linspace(0.0, path, n_station + 1)
    sx = np.interp(targets, cum, p[:, 0])
    sy = np.interp(targets, cum, p[:, 1])
    headings = np.degrees(np.arctan2(np.diff(sy), np.diff(sx)))
    dh = (np.diff(headings) + 180.0) % 360.0 - 180.0
    curvature_std = float(np.std(dh)) if dh.size else 0.0
    # total-least-squares best-fit line perpendicular deviations
    q = p - p.mean(axis=0)
    cov = q.T @ q
    evals, evecs = np.linalg.eigh(cov)
    perp = evecs[:, np.argmin(evals)]
    dev = np.abs(q @ perp)
    return {
        "sinuosity": float(sinuosity),
        "curvature_std_deg": float(curvature_std),
        "rms_perp_dev_m": float(np.sqrt((dev ** 2).mean())),
        "max_perp_dev_m": float(dev.max()),
    }


def run_detection(s_anom, delta_db, d_vol, pixel_size_m,
                  percentile=99.5, sigmas=(1, 2, 4, 8), closing_radius=2,
                  min_skeleton_path_km=1.5, min_candidate_length_km=2.0,
                  min_contrast_db=4.0, max_sinuosity=2.8,
                  min_sinuosity=1.15, min_curvature_std_deg=0.05,
                  min_rms_perp_dev_m=15.0,
                  geo=None, prefix="TGT", valid_mask=None,
                  bridge_gap_m=250.0, bridge_bearing_deg=20.0):
    """Full Agent 3 mining chain. Returns candidates + diagnostics.

    geo = {"x0", "y_top"} anchors the metric (north-up) frame; if omitted a
    local metric frame anchored at (0, rows*pixel_size_m) is used.

    Round-8: valid_mask restricts the Frangi percentile threshold to
    valid pixels (swath-edge no-data garbage must not steal the
    threshold); bridge_gap_m/bridge_bearing_deg link collinear skeleton
    endpoints across transverse-dune gaps BEFORE the min-length filters.

    Round-9 (directive item 3): natural-river geometry gates --
    min_sinuosity (default 1.15, up from the 1.02 straight_sinuosity
    Gate-1 heuristic) plus the non-zero-curvature-variance requirement
    (min_curvature_std_deg at ~100 m stations, OR the staircase-safe
    collinearity bound min_rms_perp_dev_m: a ruler-straight border
    fence / canal lining / salt bund digitization stays within ~1 px
    (<= 15 m RMS) of its best-fit straight line; a real meander deviates
    tens to hundreds of metres) reject straight anthropogenic lines
    deterministically, BEFORE any gate runs.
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
    if valid_mask is not None:
        vm = np.asarray(valid_mask, bool)
        vm = vm & np.isfinite(resp)
        if vm.any():
            thr = np.percentile(resp[vm], percentile)
        else:
            thr = np.percentile(resp, percentile)
    else:
        thr = np.percentile(resp, percentile)
    mask = resp > thr
    if closing_radius > 0:
        mask = binary_dilation(mask, structure=disk(closing_radius))
        mask = _binary_erosion(mask, closing_radius)

    labeled, n_comp = label(mask, structure=_EIGHT)
    skel_all = skeletonize(mask)

    n_bridges = 0
    if bridge_gap_m and bridge_gap_m > 0 and n_comp > 1:
        mask, skel_all, labeled, n_comp, n_bridges = \
            _bridge_collinear_components(
                mask, skel_all, labeled, pixel_size_m,
                gap_m=bridge_gap_m, bearing_deg=bridge_bearing_deg)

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
    bridged = {"n_bridges": int(n_bridges),
               "gap_m": float(bridge_gap_m),
               "bearing_deg": float(bridge_bearing_deg)}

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
        geom = longest_path_geometry(pts)
        curvature_std_deg = geom["curvature_std_deg"]
        rms_perp_dev_m = geom["rms_perp_dev_m"]
        max_perp_dev_m = geom["max_perp_dev_m"]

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
            curvature_std_deg=curvature_std_deg,
            rms_perp_dev_m=rms_perp_dev_m, max_perp_dev_m=max_perp_dev_m,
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
        # round-9 item 3: natural-river geometry -- ruler-straight
        # anthropogenic lines (fences / canal linings / salt bunds) are
        # deterministically rejected before any gate runs
        if sinuosity < min_sinuosity:
            prefilter_rejections.append({
                "stage": "PRE_FILTER",
                "code": "STRAIGHT_GEOMETRY_SINUOSITY_LT_%.2f" % min_sinuosity,
                "candidate_id": cid,
                "metrics": {"sinuosity": round(sinuosity, 4),
                            "curvature_std_deg": round(curvature_std_deg, 4),
                            "rms_perp_dev_m": round(rms_perp_dev_m, 1),
                            "max_perp_dev_m": round(max_perp_dev_m, 1)},
                "utc": utc_now(),
            })
            continue
        # round-9 item 3: non-zero curvature variance / collinearity --
        # a ruler-straight line has ~zero heading-change variance AND
        # stays within ~1 px of its best-fit straight line (the Kutch
        # embankment entries: RMS perp dev 6-7 m vs 39-49 m for the
        # retained sinuous reaches)
        collinear = (
            (min_curvature_std_deg > 0
             and curvature_std_deg < min_curvature_std_deg)
            or (min_rms_perp_dev_m > 0
                and rms_perp_dev_m < min_rms_perp_dev_m))
        if collinear:
            prefilter_rejections.append({
                "stage": "PRE_FILTER", "code": "ZERO_CURVATURE_VARIANCE",
                "candidate_id": cid,
                "metrics": {"sinuosity": round(sinuosity, 4),
                            "curvature_std_deg": round(curvature_std_deg, 4),
                            "rms_perp_dev_m": round(rms_perp_dev_m, 1),
                            "max_perp_dev_m": round(max_perp_dev_m, 1),
                            "thresholds": {"min_curvature_std_deg": min_curvature_std_deg,
                                           "min_rms_perp_dev_m": min_rms_perp_dev_m}},
                "utc": utc_now(),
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
        "bridged": bridged,
        "prefilter_rejections": prefilter_rejections,
        "threshold_value": float(thr),
        "percentile": percentile,
        "valid_mask_threshold": valid_mask is not None,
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
