"""Agent 4 -- Adversarial Falsifier (sequential rejection gates).

Every candidate is presumed a false positive until it survives:
  GATE 1  anthropogenic infrastructure cross-check (OSM overlap / straight
          constant-width geometry)
  GATE 2  topographic layover & dune slip-face check (DEM slope + ridge
          azimuth alignment)
  GATE 2.5  dune-crest azimuth alignment / interdune-corridor confounder
          (multi-scale GST orientation field; scored reject rule per
          docs/paleochannel_course.md section 5 -- runs only when a
          DuneOrientationField is supplied in the gate context)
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
        # round-9 item 3: 1.15 (up from 1.02/1.04) -- natural rivers are
        # sinuous; straight lines are fences/canals/bunds
        "straight_sinuosity": 1.15,
        "straight_width_cv": 0.12,
        "slope_deg": None,            # 2-D DEM slope array
        "max_slope_deg": 12.0,
        "dune_crest_azimuth_deg": None,
        "ridge_alignment_deg": 10.0,
        "ridge_min_slope_deg": 8.0,
        "ndvi": None,
        # round-10c: None means "no precipitation product"; a missing product
        # must never masquerade as 0.0 mm (a dry pass)
        "precip_7d_mm": None,
        "max_ndvi": 0.14,
        "max_precip_7d_mm": 2.0,
        "s_hh_db": None,
        "delta_db": None,
        "vlm_api_configured": False,
        "epsg": None,
        # -- GATE 2.5 (dune-crest alignment, docs/paleochannel_course.md s5) --
        "dune_orientation_field": None,   # DuneOrientationField (UTM, same CRS as polyline)
        "dune_wavelength_m": None,        # overrides field.wavelength_m when set
        "crest_lines_utm": None,          # optional list[LineString] override
        "gate25_max_reject_delta_deg": 10.0,
        "gate25_min_f15": 0.70,
        "gate25_aligned_length_factor": 1.5,
        "gate25_soft_delta_deg": 25.0,
        "gate25_min_valid_coverage": 0.60,
        "gate25_crest_crossing_safe": 0.30,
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
    n_osm = len(ctx.get("osm_lines_utm") or [])
    metrics = {"osm_overlap_fraction": round(float(overlap), 4),
               "sinuosity": round(float(cand.sinuosity), 4),
               "width_cv": round(float(cand.width_cv), 4),
               "osm_buffer_m": ctx["osm_buffer_m"],
               # round-10c: an empty OSM vector set (mirror outage) means the
               # infrastructure cross-check did NOT run; say so instead of
               # reporting a clean GATE1 pass
               "inputs": {"osm_lines": n_osm}}
    if n_osm == 0:
        metrics["status"] = "INCOMPLETE_INPUTS"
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
               "ridge_aligned": bool(align),
               # round-10c: declare whether the DEM slope input existed at all
               "inputs": {"slope_deg": slope is not None,
                          "dune_crest_azimuth_deg":
                              ctx.get("dune_crest_azimuth_deg") is not None}}
    if slope is None:
        metrics["status"] = "INCOMPLETE_INPUTS"
    if (mean_slope is not None and mean_slope > ctx["max_slope_deg"]) or align:
        return False, _record(cand, "GATE2", "TOPOGRAPHIC_DUNE_ARTIFACT", metrics)
    return True, _record(cand, "GATE2", None, metrics)


def gate3_moisture(cand, ctx):
    """GATE 3 -- optical & moisture transparency check.

    Round-10c: the inputs are declared explicitly. A missing NDVI or
    precipitation product is NOT silently treated as "dry and bare" (which is
    how a fail-open gate let candidates through); it is recorded as
    INCOMPLETE_INPUTS so the caller can report that the gate was only partial.
    """
    ndvi = ctx.get("ndvi")
    mean_ndvi = None
    if ndvi is not None:
        mean_ndvi = float(np.mean(ndvi[cand.skel_rows, cand.skel_cols]))
    precip_raw = ctx.get("precip_7d_mm")
    precip = None if precip_raw is None else float(precip_raw)
    inputs = {"ndvi": ndvi is not None, "precip_7d_mm": precip is not None}
    metrics = {"mean_ndvi": None if mean_ndvi is None else round(mean_ndvi, 4),
               "precip_7d_mm": precip,
               "max_ndvi": ctx["max_ndvi"],
               "max_precip_7d_mm": ctx["max_precip_7d_mm"],
               "inputs": inputs}
    if not all(inputs.values()):
        metrics["status"] = "INCOMPLETE_INPUTS"
    if (mean_ndvi is not None and mean_ndvi > ctx["max_ndvi"]) or \
            (precip is not None and precip > ctx["max_precip_7d_mm"]):
        return False, _record(cand, "GATE3", "SURFACE_VEGETATION_OR_MOISTURE",
                              metrics)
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

    # Round-10: a REAL multimodal review, when one has been recorded for
    # this chip (state/gate4_visual_review.jsonl), is authoritative. The
    # deterministic surrogate below stays as the no-VLM fallback and its
    # substitution is always logged (round-9 behaviour preserved).
    review = ctx.get("vision_review")
    metrics.update({
        "swath_seam_jump_db": round(jump, 3),
        "swath_seam_threshold_db": round(thresh, 3),
        "swath_seam_column": seam_col,
        "agricultural_grid": grid_metrics or False,
        "vlm_mode": ("MULTIMODAL_VISUAL_REVIEW" if review
                     else "DETERMINISTIC_SURROGATE_NO_VLM_API"),
        "chip_path": str(chip_path) if chip_path else None,
    })
    if review:
        metrics.update({
            "reviewer_model": review.get("reviewer_model"),
            "prompt_sha256": review.get("prompt_sha256"),
            "visual_verdict": review.get("verdict"),
            "visual_reason": review.get("reason"),
            "panel_notes": review.get("panel_notes") or {},
        })
        verdict = str(review.get("verdict", "abstain")).lower()
        if verdict == "reject":
            return False, _record(cand, "GATE4", "VISUAL_REVIEW_REJECT", metrics)
        if verdict == "accept":
            return True, _record(cand, "GATE4", None, metrics)
        # abstain: never silently promote -- keep the surrogate's guards
        metrics["visual_abstain"] = True
    if seam:
        return False, _record(cand, "GATE4", "SENSOR_SWATH_SEAM", metrics)
    if grid:
        return False, _record(cand, "GATE4", "AGRICULTURAL_GRID_PATTERN", metrics)
    return True, _record(cand, "GATE4", None, metrics)


# ---------------------------------------------------------------------------
def gate25_dune_alignment(cand, ctx):
    """GATE 2.5 -- dune-crest azimuth alignment (interdune confounder).

    Scored rule (docs/paleochannel_course.md section 5d, NOT naked-binary --
    Kar 2020 documents dune realignment along buried-valley margins, so
    azimuth alone must never hard-reject a true channel):
      REJECT  mean axial delta <= 10 deg AND f15 >= 0.70 AND aligned
              length >= 1.5 x dune wavelength  ->  INTERDUNE_CORRIDOR
      SOFT-FLAG  mean delta in (10, 25] deg, or aligned-but-not-rejectable
              -> crest-crossing discriminator (>30% of nearby crests
              crossed clears it; periodic interdune family rejects it;
              otherwise KEEP for review, never silently reject)
      ABSTAIN  mean delta > 25 deg, or valid dune coverage < 60% of the
              buffered skeleton, or no orientation field supplied.
    """
    from .dune_orientation import (
        crest_crossing_fraction,
        crest_skeleton_lines,
        interdune_periodic,
        station_alignment_stats,
    )

    fld = ctx.get("dune_orientation_field")
    if fld is None:
        return True, _record(cand, "GATE25", None,
                             {"status": "ABSTAIN_NO_ORIENTATION_FIELD"})
    poly = getattr(cand, "polyline_utm", None)
    if poly is None or float(poly.length) <= 0:
        return True, _record(cand, "GATE25", None,
                             {"status": "ABSTAIN_NO_POLYLINE"})
    lam = ctx.get("dune_wavelength_m") or getattr(fld, "wavelength_m", None)
    stats = station_alignment_stats(poly, fld, wavelength_m=lam)
    metrics = {k: stats.get(k) for k in
               ("mean_delta_deg", "f10", "f15", "aligned_length_m",
                "coverage", "axial_concentration", "bimodal_fraction",
                "n_stations", "covered", "status")}
    metrics["dune_wavelength_m"] = lam
    if stats["coverage"] < ctx["gate25_min_valid_coverage"]:
        metrics["status"] = "ABSTAIN_LOW_VALID_COVERAGE"
        return True, _record(cand, "GATE25", None, metrics)
    mean_d = stats["mean_delta_deg"]
    # without a wavelength the aligned-length criterion cannot be verified
    # -> treat as unmet (candidate falls to the corroborated soft band)
    aligned_ok = bool(lam is not None
                     and stats["aligned_length_m"] >=
                     ctx["gate25_aligned_length_factor"] * float(lam))
    reject = (mean_d <= ctx["gate25_max_reject_delta_deg"]
              and stats["f15"] >= ctx["gate25_min_f15"]
              and aligned_ok)
    if reject:
        metrics["status"] = "INTERDUNE_CORRIDOR_REJECT"
        return False, _record(cand, "GATE25", "INTERDUNE_CORRIDOR", metrics)
    if mean_d <= ctx["gate25_soft_delta_deg"]:
        # soft band: crest-crossing discriminator + periodicity check
        lines = ctx.get("crest_lines_utm")
        if lines is None:
            try:
                lines = crest_skeleton_lines(fld)
            except Exception:  # noqa: BLE001 -- abstain, never crash the chain
                lines = None
        if lines:
            xf = crest_crossing_fraction(poly, list(lines))
            metrics["crest_crossing_fraction"] = xf
            if xf is not None and xf > ctx["gate25_crest_crossing_safe"]:
                metrics["status"] = "SOFT_FLAG_CLEARED_BY_CREST_CROSSING"
                return True, _record(cand, "GATE25", None, metrics)
            per, per_metrics = interdune_periodic(fld, poly, lam)
            metrics["interdune_periodicity"] = per_metrics
            if per is True:
                metrics["status"] = "INTERDUNE_PERIODIC_FAMILY"
                return False, _record(cand, "GATE25", "INTERDUNE_CORRIDOR",
                                      metrics)
            metrics["status"] = "SOFT_FLAG_UNRESOLVED_KEEP_FOR_REVIEW"
            return True, _record(cand, "GATE25", None, metrics)
        metrics["status"] = "SOFT_FLAG_UNRESOLVED_NO_CREST_DATA"
        return True, _record(cand, "GATE25", None, metrics)
    metrics["status"] = "PASS_DELTA_ABOVE_SOFT_BAND"
    return True, _record(cand, "GATE25", None, metrics)


def run_four_gates(cand, ctx, chip_dir=None):
    """Run gates 1->2.5->3->4; first failure stops and is returned.

    Historical name kept (call sites); gate 2.5 runs between gates 2 and 3
    whenever a dune orientation field is present in the context. Never
    raises.
    """
    records = []
    for gate in (gate1_infrastructure, gate2_topography,
                 gate25_dune_alignment, gate3_moisture):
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
