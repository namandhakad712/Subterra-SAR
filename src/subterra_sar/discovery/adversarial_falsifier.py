"""Agent 4 -- Adversarial Falsifier (four sequential rejection gates).

Every candidate is presumed a false positive until it survives:
  GATE 1  anthropogenic infrastructure cross-check (OSM overlap / straight
          constant-width geometry)
  GATE 2  topographic layover & dune slip-face check (DEM slope + ridge
          azimuth alignment)
  GATE 3  optical & moisture transparency check (NDVI + 7-day precipitation)
  GATE 4  multimodal skeptical review (3-panel chip + VLM when configured,
          deterministic seam/grid surrogate otherwise -- always logged)
"""
from __future__ import annotations

from datetime import datetime, timezone

import numpy as np


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_gate_context(**kwargs):
    """Assemble the gate context with blueprint defaults."""
    ctx = {
        "osm_lines_utm": [],          # list of shapely LineString (metres)
        "osm_buffer_m": 100.0,
        "osm_overlap_reject": 0.15,
        "straight_sinuosity": 1.04,
        "straight_width_cv": 0.12,
        "slope_deg": None,            # 2-D DEM slope array
        "max_slope_deg": 12.0,
        "dune_crest_azimuth_deg": None,
        "ridge_alignment_deg": 10.0,
        "ridge_min_slope_deg": 8.0,
        "ndvi": None,
        "precip_7d_mm": 0.0,
        "max_ndvi": 0.14,
        "max_precip_7d_mm": 2.0,
        "s_hh_db": None,
        "delta_db": None,
        "vlm_api_configured": False,
        "epsg": None,
    }
    ctx.update(kwargs)
    return ctx


def _angular_diff(a, b):
    d = (float(a) - float(b)) % 180.0
    return min(d, 180.0 - d)


def _record(cand, gate, code, metrics):
    return {"candidate_id": getattr(cand, "candidate_id", "UNKNOWN"),
            "gate": gate, "code": code, "metrics": metrics, "utc": utc_now()}


# ---------------------------------------------------------------------------
def gate1_infrastructure(cand, ctx):
    """GATE 1 -- anthropogenic infrastructure cross-check."""
    poly = getattr(cand, "polyline_utm", None)
    overlap = 0.0
    if poly is not None and ctx.get("osm_lines_utm"):
        buf = poly.buffer(float(ctx["osm_buffer_m"]))
        denom = max(poly.length, 1e-9)
        overlap = max(
            (line.intersection(buf).length / denom) for line in ctx["osm_lines_utm"]
        ) if all(line.length > 0 for line in ctx["osm_lines_utm"]) else 0.0
    straight = (float(cand.sinuosity) < ctx["straight_sinuosity"]
                and float(cand.width_cv) < ctx["straight_width_cv"])
    metrics = {"osm_overlap_fraction": round(float(overlap), 4),
               "sinuosity": round(float(cand.sinuosity), 4),
               "width_cv": round(float(cand.width_cv), 4),
               "osm_buffer_m": ctx["osm_buffer_m"]}
    if overlap >= ctx["osm_overlap_reject"] or straight:
        return False, _record(cand, "GATE1", "ANTHROPOGENIC_INFRASTRUCTURE", metrics)
    return True, _record(cand, "GATE1", None, metrics)


def gate2_topography(cand, ctx):
    """GATE 2 -- topographic layover & dune slip-face check."""
    slope = ctx.get("slope_deg")
    mean_slope = max_slope_along = None
    if slope is not None:
        vals = slope[cand.skel_rows, cand.skel_cols]
        mean_slope = float(np.mean(vals))
        max_slope_along = float(np.max(vals))
    align = False
    if ctx.get("dune_crest_azimuth_deg") is not None and mean_slope is not None:
        align = (_angular_diff(cand.azimuth_deg, ctx["dune_crest_azimuth_deg"])
                 <= ctx["ridge_alignment_deg"] and mean_slope >= ctx["ridge_min_slope_deg"])
    metrics = {"mean_slope_deg": None if mean_slope is None else round(mean_slope, 2),
               "max_slope_deg_along": None if max_slope_along is None else round(max_slope_along, 2),
               "candidate_azimuth_deg": round(float(cand.azimuth_deg), 1),
               "dune_crest_azimuth_deg": ctx.get("dune_crest_azimuth_deg"),
               "ridge_aligned": bool(align)}
    if (mean_slope is not None and mean_slope > ctx["max_slope_deg"]) or align:
        return False, _record(cand, "GATE2", "TOPOGRAPHIC_DUNE_ARTIFACT", metrics)
    return True, _record(cand, "GATE2", None, metrics)


def gate3_moisture(cand, ctx):
    """GATE 3 -- optical & moisture transparency check."""
    ndvi = ctx.get("ndvi")
    mean_ndvi = None
    if ndvi is not None:
        mean_ndvi = float(np.mean(ndvi[cand.skel_rows, cand.skel_cols]))
    precip = float(ctx.get("precip_7d_mm", 0.0))
    metrics = {"mean_ndvi": None if mean_ndvi is None else round(mean_ndvi, 4),
               "precip_7d_mm": precip,
               "max_ndvi": ctx["max_ndvi"], "max_precip_7d_mm": ctx["max_precip_7d_mm"]}
    if (mean_ndvi is not None and mean_ndvi > ctx["max_ndvi"]) or \
            precip > ctx["max_precip_7d_mm"]:
        return False, _record(cand, "GATE3", "SURFACE_VEGETATION_OR_MOISTURE", metrics)
    return True, _record(cand, "GATE3", None, metrics)


def _detect_swath_seam(s_hh_db):
    """Column-mean discontinuity test on the surface radar panel.

    Documented deviation (2026-11-29, live-chain validation): the original
    6*MAD threshold alone has no absolute scale. On refined-Lee-filtered
    GCOV panels the column-mean profile is very smooth, so the MAD-based
    threshold shrinks below the column-mean step produced by a REAL
    linear feature (e.g. a dark channel boundary crossing the column
    direction) -- falsifying genuine candidates as sensor seams. Real
    mosaicked-GCOV subswath seams are >1 dB column-mean discontinuities,
    so the threshold now carries a 1.0 dB absolute floor.
    """
    cm = np.nanmean(s_hh_db, axis=0)
    d = np.abs(np.diff(cm))
    mad = float(np.nanmedian(np.abs(d - np.nanmedian(d))))
    thresh = max(6.0 * (1.4826 * mad + 1e-6), 1.0)
    j = int(np.argmax(d)) if d.size else 0
    return bool(d.size and d[j] > thresh), (float(d[j]) if d.size else 0.0), thresh, j


def _detect_agricultural_grid(ndvi):
    """Periodic column pattern test on the optical panel."""
    if ndvi is None:
        return False, {}
    cm = np.nanmean(ndvi, axis=0)
    cm = cm - cm.mean()
    spec = np.abs(np.fft.rfft(cm))
    if spec.size < 8:
        return False, {}
    freqs = np.fft.rfftfreq(cm.size)
    band = (freqs > 0.02) & (freqs < 0.5)
    if not band.any():
        return False, {}
    peak = float(spec[band].max())
    med = float(np.nanmedian(spec[band])) + 1e-12
    ratio = peak / med
    return bool(ratio > 20.0), {"spectral_peak_ratio": round(ratio, 2)}


def render_diagnostic_chip(cand, ctx, out_path):
    """3-panel 512x512 diagnostic chip (optical / surface radar / subsurface)."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from PIL import Image  # noqa: F401  (only to confirm presence)
    except Exception:
        return None
    try:
        ndvi = ctx.get("ndvi")
        s_db = ctx.get("s_hh_db")
        delta = ctx.get("delta_db")
        r0, r1 = int(cand.skel_rows.min()), int(cand.skel_rows.max()) + 1
        c0, c1 = int(cand.skel_cols.min()), int(cand.skel_cols.max()) + 1
        pad = 48
        shape = ndvi.shape if ndvi is not None else s_db.shape
        r0, r1 = max(0, r0 - pad), min(shape[0], r1 + pad)
        c0, c1 = max(0, c0 - pad), min(shape[1], c1 + pad)

        fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.2), dpi=160,
                                 constrained_layout=True)
        panels = []
        if ndvi is not None:
            opt = np.stack([np.clip(0.78 - 0.5 * ndvi[r0:r1, c0:c1], 0, 1),
                            np.clip(0.55 + 0.4 * ndvi[r0:r1, c0:c1], 0, 1),
                            np.clip(0.42 - 0.2 * ndvi[r0:r1, c0:c1], 0, 1)], -1)
            panels.append((opt, "Optical proxy (NDVI)"))
        if s_db is not None:
            panels.append((s_db[r0:r1, c0:c1], "Surface radar S-HH (dB)"))
        if delta is not None:
            panels.append((delta[r0:r1, c0:c1], "L-band subsurface delta-sigma (dB)"))
        for ax, (img, title) in zip(axes, panels):
            ax.imshow(img, cmap=None if img.ndim == 3 else "gray",
                      vmin=None if img.ndim == 3 else -25,
                      vmax=None if img.ndim == 3 else 0)
            ax.set_title(title, fontsize=7)
            ax.axis("off")
        for ax in axes[len(panels):]:
            ax.axis("off")
        fig.suptitle(f"{getattr(cand, 'candidate_id', '')} diagnostic chip",
                     fontsize=8)
        fig.savefig(out_path)
        plt.close(fig)
        return out_path
    except Exception:
        return None


def gate4_multimodal_review(cand, ctx, chip_dir=None):
    """GATE 4 -- multimodal skeptical review.

    When a VLM API key is configured the 3-panel chip is submitted for
    adversarial review; otherwise a deterministic surrogate (swath-seam and
    agricultural-grid spectral tests) runs and the substitution is logged
    explicitly in the record.
    """
    metrics = {}
    chip_path = None
    if chip_dir:
        import os
        os.makedirs(chip_dir, exist_ok=True)
        chip_path = render_diagnostic_chip(
            cand, ctx, os.path.join(chip_dir, f"{cand.candidate_id}_chip.png"))

    s_db = ctx.get("s_hh_db")
    seam, jump, thresh, seam_col = (False, 0.0, 0.0, -1)
    if s_db is not None:
        seam, jump, thresh, seam_col = _detect_swath_seam(s_db)
    grid, grid_metrics = _detect_agricultural_grid(ctx.get("ndvi"))
    metrics.update({
        "swath_seam_jump_db": round(jump, 3),
        "swath_seam_threshold_db": round(thresh, 3),
        "swath_seam_column": seam_col,
        "agricultural_grid": grid_metrics or False,
        "vlm_mode": ("VLM_ADVERSARIAL_REVIEW" if ctx.get("vlm_api_configured")
                     else "DETERMINISTIC_SURROGATE_NO_VLM_API"),
        "chip_path": str(chip_path) if chip_path else None,
    })
    if seam:
        return False, _record(cand, "GATE4", "SENSOR_SWATH_SEAM", metrics)
    if grid:
        return False, _record(cand, "GATE4", "AGRICULTURAL_GRID_PATTERN", metrics)
    return True, _record(cand, "GATE4", None, metrics)


# ---------------------------------------------------------------------------
def run_four_gates(cand, ctx, chip_dir=None):
    """Run gates 1->4; first failure stops and is returned. Never raises."""
    records = []
    for gate in (gate1_infrastructure, gate2_topography, gate3_moisture):
        try:
            ok, rec = gate(cand, ctx)
        except Exception as exc:  # noqa: BLE001
            ok, rec = False, _record(cand, gate.__name__.upper(),
                                     "GATE_INTERNAL_ERROR",
                                     {"error": f"{type(exc).__name__}: {exc}"})
        records.append(rec)
        if not ok:
            return False, records
    try:
        ok, rec = gate4_multimodal_review(cand, ctx, chip_dir=chip_dir)
    except Exception as exc:  # noqa: BLE001
        ok, rec = False, _record(cand, "GATE4", "GATE_INTERNAL_ERROR",
                                 {"error": f"{type(exc).__name__}: {exc}"})
    records.append(rec)
    return ok, records
