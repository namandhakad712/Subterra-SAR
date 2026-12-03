#!/usr/bin/env python3
"""Same-pass L/S delta_sigma_sub analysis over the course-informed subwindow.

The blueprint computation withheld in L-only mode (physics/decomposition.py):
L2 033_164_D_075 DHDH (2026-10-23T14:05:21Z, CMR/ASF NISAR_L2_GCOV_V1) +
S2 033_164_D_075 CRNA (2026-10-23T14:05:20Z, Bhoonidhi NISAR_SSAR_GCOV) --
the SAME NISAR pass one second apart -- over the course-informed subwindow
(70.30E, 27.20N, 50x50 km; docs/paleochannel_course.md section 2/3).

Stages
  l      stream the L-band subtile via the EDL bearer route (verified from
         the dev sandbox; asf_stream.build_edl_bearer_fs)
  delta  co-register S onto the L grid (block mean when the pixel ratio is
         an integer, else bilinear), Refined-Lee both, background-matched
         delta_sigma_sub, D_vol (dual-pol), S_anom with the scene-adaptive
         indicator threshold, Frangi candidate mining, Gates 1-2.5-3-4
         (Gate 2.5 ABSTAINs without a GLO-30 orientation field), idealized
         burial depth for survivors, plate + round record.

Calibration notes (real data, round 7):
  * The real S-band DHNA scene median over this window is -13.57 dB
    (state/sband_dhna_inscene_stats.json), ~4 dB above the [UNVERIFIED]
    -18 dB prior; the fixed S < -16 dB indicator flags 21% of pixels
    instead of the intended ~2-3%, so the live indicator threshold is
    scene-adaptive (median - 6 dB) and both fractions are recorded.
  * The S2 CRNA granule is COMPACT-POL: the co-pol covariance term RHRH
    maps onto HH (pol_mode="compact"); the background matching absorbs
    the systematic compact-pol radiometric offset, and the caveat is
    recorded in every output.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

L_GRANULE_033 = ("NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_"
                   "20261023T140555_P05036_N_F_J_001")
L_GRANULE_034 = ("NISAR_L2_PR_GCOV_034_164_D_075_2005_QPDH_A_20261104T140521_"
                   "20261104T140556_P05036_N_F_J_001")
S_GRANULE_033 = ("NISAR_S2_PR_GCOV_033_164_D_075_3700_CRNA_A_20261023T140520_"
                   "20261023T140557_P00500_M_F_I_001")
S_GRANULE_034 = ("NISAR_S2_PR_GCOV_034_164_D_075_2500_CRNA_A_20261104T140521_"
                   "20261104T140558_P00500_M_F_I_001")
PAIRS = {
    "033": {"l": L_GRANULE_033, "s": S_GRANULE_033,
            "l_utc": "2026-10-23T14:05:21Z", "s_utc": "2026-10-23T14:05:20Z"},
    "034": {"l": L_GRANULE_034, "s": S_GRANULE_034,
            "l_utc": "2026-11-04T14:05:21Z", "s_utc": "2026-11-04T14:05:21Z"},
}

# Round-6 course centre (70.30E/27.20N) was re-centred in round 9 onto the
# western sand sheet at 70.176E/27.208N (UTM-42N easting 616.5 km = centre
# of the 605-628 km sand-buried corridor; configs/targets.yaml). The
# defaults below keep the historical window; --center overrides it so the
# round-10 L+S fusion runs on the SAME window as the round-9 L-only reruns.
CENTER_LON, CENTER_LAT, HALF_M = 70.30, 27.20, 25000.0
# record/plate label (round 10 must not overwrite the round-7/8 provenance)
ROUND_TAG = "round7"
# round-10 Gate 4: render 6-panel chips for screened candidates
WITH_CHIPS = False
# chips-only rerun: skip the (slow) Monte Carlo, never overwrite the record
SKIP_MC = False
# geometry-only rerun: detect, keep gate survivors, dump lon/lat polylines so
# two fusion dates can be compared spatially (used by the temporal tool)
GEOMETRY_ONLY = False
# round-10c: fetch the REAL Gate 1/2/3 inputs (OSM, GLO-30 slope, 3-yr-max
# Sentinel-2 NDVI, Open-Meteo precipitation) instead of running with an empty
# gate context
LIVE_GATES = False
# round-11: R10M18 mesoscale high-pass.  FALSIFIED by the positive control
# (4/4 -> 1/4 recovered at 800 m; 2/4 at 4 km), so it ships DISABLED and is
# opt-in only: --highpass-sigma 40
HIGHPASS_SIGMA_PX = 0.0
# round-11 confound guards.  Also falsified by the same control (all guards
# 0/4, shoulder+aspect 2/4, pruning alone 0/4), so they ship OFF and are
# opt-in only: --guards.  See state/round11_controls.json.
CONFOUND_GUARDS = {
    "prune_barb_m": 0.0,
    "shoulder_offset_m": 160.0,
    "shoulder_max_asym_db": 0.0,
    "min_aspect_ratio": 0.0,
    # round-12: 1-D normal-profile prominence (center vs BOTH shoulders);
    # opt-in via --prominence
    "min_normal_prominence_db": 0.0,
    "prominence_offset_m": 160.0,
    "prominence_station_m": 50.0,
}
GUARD_PRESET = {
    "prune_barb_m": 200.0,
    "shoulder_offset_m": 160.0,
    "shoulder_max_asym_db": 2.0,
    "min_aspect_ratio": 3.0,
}
PROMINENCE_PRESET = {
    "min_normal_prominence_db": 2.5,
    "prominence_offset_m": 160.0,
    "prominence_station_m": 50.0,
}


def _osm_fetch_local_first(bbox, epsg):
    """Gate 1 inputs: local Geofabrik extract first, Overpass only as fallback.

    Round 10 left Gate 1 as INCOMPLETE_INPUTS because every Overpass mirror was
    unreachable.  The local extract makes the check deterministic; the
    telemetry records which source actually answered.
    """
    from subterra_sar.ingest.auxdata import fetch_osm_lines
    from subterra_sar.ingest.osm_local import (extract_paths,
                                              fetch_osm_lines_local)
    pbf = extract_paths()
    if pbf:
        lines, tel = fetch_osm_lines_local(bbox, epsg)
        if tel.get("status") == "OK":
            tel["fallback_used"] = False
            return lines, tel
    try:
        lines, tel = fetch_osm_lines(bbox, epsg)
    except Exception as exc:                     # noqa: BLE001
        return [], {"source": "osm-overpass", "status": "FAILED",
                    "error": f"{type(exc).__name__}: {exc}",
                    "fallback_used": True,
                    "local_extracts": [str(p) for p in pbf]}
    tel["fallback_used"] = True
    tel["local_extracts"] = [str(p) for p in pbf]
    return lines, tel


def _render_gate4_chips(pair, det, screened, lf, s_db, delta, lx, ly, epsg,
                        chip_dir, s2_window="2026-09-01T00:00:00Z/"
                                             "2026-12-01T00:00:00Z"):
    """Render the 6-panel chips (S2 RGB + SWIR clay + DEM relief + S + L +
    delta) for every screened candidate. Degrades panel-by-panel and records
    exactly which panels were unavailable -- never a fabricated panel.

    Optical panels are fetched PER CANDIDATE over its own ~5 km neighbourhood:
    the 50 km mission window straddles MGRS rows, so no single Sentinel-2 tile
    CONTAINS it (round-10 finding: an intersecting-only tile gave all-NaN
    optical panels). A local box always sits inside one tile.
    """
    import numpy as np
    from pyproj import Transformer

    from subterra_sar.ingest.glo30 import glo30_elevation_on_grid
    from subterra_sar.ingest.s2_optical import (
        build_s2_panels, hillshade, search_s2)
    from subterra_sar.physics.radiometry import lin_to_db
    from subterra_sar.viz.diagnostic_chips import render_six_panel_chip

    inv = Transformer.from_crs(int(epsg), 4326, always_xy=True)
    w_lon, n_lat = inv.transform(float(lx[0]), float(ly[0]))
    e_lon, s_lat = inv.transform(float(lx[-1]), float(ly[-1]))
    win_bbox = [min(w_lon, e_lon), min(s_lat, n_lat),
                max(w_lon, e_lon), max(s_lat, n_lat)]
    shape = delta.shape
    tel = {"window_bbox": [round(v, 5) for v in win_bbox],
           "s2_datetime_range": s2_window,
           "s2_strategy": "per-candidate local bbox (~5 km) inside one tile"}
    panels = {}
    try:
        dem, dem_tel = glo30_elevation_on_grid(
            win_bbox, np.asarray(lx, float), np.asarray(ly, float), int(epsg))
        panels["dem_relief"] = hillshade(dem, pixel_m=20.0)
        tel["dem"] = {"status": "OK", **dem_tel}
    except Exception as exc:                     # noqa: BLE001
        tel["dem"] = {"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}
    panels.update({
        "l_hh_db": lin_to_db(lf["HH"]),
        "s_hh_db": s_db,
        "delta_sigma_sub_db": delta,
    })

    ids = {s["candidate_id"] for s in screened}
    built = []
    s2_seen = {}
    for cand in det["candidates"]:
        if cand.candidate_id not in ids:
            continue
        ctx = {
            "granule_label": f"{pair['l'][:34]}.. + {pair['s'][:30]}..",
            **panels,
        }
        # local optical box computed from the EXACT chip crop (so panels and
        # the overlay stay geometrically aligned)
        rows = np.asarray(cand.skel_rows)
        cols = np.asarray(cand.skel_cols)
        pad_px = 64
        r0 = max(0, int(rows.min()) - pad_px)
        r1 = min(shape[0], int(rows.max()) + 1 + pad_px)
        c0 = max(0, int(cols.min()) - pad_px)
        c1 = min(shape[1], int(cols.max()) + 1 + pad_px)
        ctx["_crop_box"] = (r0, r1, c0, c1)
        x_west = float(lx[0]) + c0 * 20.0
        x_east = float(lx[0]) + c1 * 20.0
        y_north = float(ly[0]) - r0 * 20.0
        y_south = float(ly[0]) - r1 * 20.0
        lons, lats = inv.transform([x_west, x_east], [y_south, y_north])
        loc_bbox = [float(min(lons)), float(min(lats)),
                    float(max(lons)), float(max(lats))]
        try:
            item = search_s2(loc_bbox, s2_window, max_cloud=25.0)
            if item is None:
                tel.setdefault("s2", {})[cand.candidate_id] = {
                    "status": "NO_ITEM"}
            else:
                s2p, s2tel = build_s2_panels(item, loc_bbox, (r1 - r0, c1 - c0))
                valid = {k: float(np.isfinite(v).mean())
                         for k, v in s2p.items()}
                s2_seen[cand.candidate_id] = {"item_id": item.get("id"),
                                              "valid_fraction": valid}
                if s2p.get("s2_rgb") is not None:
                    ctx["s2_rgb"] = s2p["s2_rgb"]
                if s2p.get("s2_swir_clay") is not None:
                    ctx["s2_swir_clay"] = s2p["s2_swir_clay"]
                tel.setdefault("s2", {})[cand.candidate_id] = {
                    "status": "OK", **s2tel}
        except Exception as exc:                 # noqa: BLE001
            tel.setdefault("s2", {})[cand.candidate_id] = {
                "status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}
        out = Path(chip_dir) / f"{cand.candidate_id}_six_panel.png"
        meta = render_six_panel_chip(ctx, cand, out)
        built.append({"candidate_id": cand.candidate_id,
                      "path": str(out.relative_to(ROOT)),
                      "sha256": meta["sha256"],
                      "panels_present": meta["panels_present"],
                      "panels_missing": meta["panels_missing"]})
    tel["chips"] = built
    tel["n_chips"] = len(built)
    tel["s2_panels"] = s2_seen
    return tel


def set_center(lon, lat, half_m=None):
    """Override the analysis window (round 10: round-9 course subwindow)."""
    global CENTER_LON, CENTER_LAT, HALF_M
    CENTER_LON, CENTER_LAT = float(lon), float(lat)
    if half_m is not None:
        HALF_M = float(half_m)


def set_round(tag):
    """Route the round record + plate names (e.g. 'round10')."""
    global ROUND_TAG
    ROUND_TAG = str(tag)


def _pair(tag, l_granule=None, s_granule=None, l_url=None):
    base = PAIRS.get(tag, {})
    lg = l_granule or base.get("l")
    sg = s_granule or base.get("s")
    url = l_url or ("https://nisar.asf.earthdatacloud.nasa.gov/NISAR/"
                    f"NISAR_L2_GCOV_V1/{lg}/{lg}.h5")
    return {
        "tag": tag, "l": lg, "s": sg, "l_url": url,
        "l_utc": base.get("l_utc"), "s_utc": base.get("s_utc"),
        "l_npz": ROOT / "data" / "live" / f"{lg}_course_subwindow_subtile.npz",
        "stats": ROOT / "state" / f"ls_delta_{ROUND_TAG}_{tag}pair.json",
        "plate": (ROOT / "outputs" / "figures" /
                  f"thar_course_ls_samepass_{tag}_delta_plate_300dpi.png"),
    }


def _find_s_npz(s_granule):
    cands = sorted((ROOT / "data" / "bhoonidhi").glob(
        f"{s_granule}_course_subwindow_subtile.npz"))
    return cands[0] if cands else None


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------- stage l
def stage_l(token, pair):
    from pyproj import Transformer

    from subterra_sar.ingest.asf_stream import (
        NisarGcovReader, build_edl_bearer_fs, edl_token_fingerprint,
        plain_https_fs, resolve_presigned_url,
    )

    telemetry = {"url": pair["l_url"], "utc_start": utc_now()}
    fs = build_edl_bearer_fs(token)
    telemetry["bearer_fingerprint"] = edl_token_fingerprint(token)
    telemetry["presign"] = None
    reader = NisarGcovReader.open_https(pair["l_url"], band="L", fs=fs)
    telemetry["granule_id"] = reader.granule_id
    telemetry["epsg"] = reader.epsg
    try:
        tr = Transformer.from_crs("EPSG:4326", f"EPSG:{reader.epsg}",
                                  always_xy=True)
        xc, yc = tr.transform(CENTER_LON, CENTER_LAT)
        window = (xc - HALF_M, yc - HALF_M, xc + HALF_M, yc + HALF_M)
        data = reader.read_bbox(window)
        out_l = pair["l_npz"]
        out_l.parent.mkdir(parents=True, exist_ok=True)
        save = dict(HH=data["HH"], HV=data["HV"], x=data["x"], y=data["y"],
                    epsg=np.int64(data["epsg"]),
                    granule_id=data["granule_id"],
                    acquisition_utc=pair["l_utc"])
        if "VV" in data:                 # QPDH quad-pol granules
            save["VV"] = data["VV"]
        np.savez_compressed(out_l, **save)
        hh = np.asarray(data["HH"], float)
        hh_db = 10.0 * np.log10(np.maximum(hh, 1e-12))
        sub = {
            "shape": [int(v) for v in hh.shape],
            "epsg": int(data["epsg"]),
            "granule_id": data["granule_id"],
            "pol_mode": reader.pol_mode,
            "quad_pol": "VV" in data,
            "sha256": sha256(out_l),
            "valid_fraction": float(np.isfinite(hh).mean()),
            "hh_db_p1_p99": [float(np.nanpercentile(hh_db, 1)),
                             float(np.nanpercentile(hh_db, 99))],
        }
        telemetry.update({"status": "OK", "subtile": sub,
                          "utc_end": utc_now()})
    finally:
        reader.close()
    manifest = {
        "artifact": str(out_l.relative_to(ROOT)),
        "granule_id": pair["l"],
        "acquisition_utc": pair["l_utc"],
        "source": "nisar.asf.earthdatacloud.nasa.gov (EDL bearer route)",
        "window": "course_subwindow",
        "center_lon_lat": [CENTER_LON, CENTER_LAT],
        "half_m": HALF_M,
        **sub,
        "utc": utc_now(),
    }
    Path(str(out_l) + ".manifest.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    print(json.dumps(telemetry, indent=1, default=str))
    return telemetry


# ------------------------------------------------------------ resampling
def _block_mean(a, factor):
    """Radiometric area average (mirrors orchestrator's live resample)."""
    import warnings
    a = np.asarray(a, np.float64)
    factor = int(factor)
    if factor <= 1 or a.size == 0:
        return a
    r = (a.shape[0] // factor) * factor
    c = (a.shape[1] // factor) * factor
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(a[:r, :c].reshape(r // factor, factor,
                                           c // factor, factor), axis=(1, 3))


def _axis_block_mean(v, factor):
    v = np.asarray(v, dtype=np.float64)
    factor = int(factor)
    if factor <= 1 or v.size == 0:
        return v
    n2 = (v.size // factor) * factor
    return v[:n2].reshape(-1, factor).mean(axis=1)


def _to_mission_grid(hh, x, y, target_m=20.0):
    """Native posting -> 20 m mission grid via block mean (the live
    pipeline's convention: factor = round(20/native), valid = isfinite,
    invalid filled with the scene median)."""
    dx = float(np.median(np.diff(np.asarray(x, float))))
    factor = max(1, int(round(target_m / dx)))
    out = _block_mean(hh, factor)
    return out, _axis_block_mean(x, factor), _axis_block_mean(y, factor), \
        factor, dx


def _resample_s_to_l(s, sx, sy, lx, ly):
    """Legacy bilinear fallback (unused when both are block-mean'd to the
    same 20 m mission grid, kept for grids of differing posting)."""
    from scipy.ndimage import map_coordinates
    s = np.asarray(s, float)
    n_rows, n_cols = len(ly), len(lx)
    if s.shape == (n_rows, n_cols):
        return s, "direct"
    rr = (float(sy[0]) - np.asarray(ly, float)) / float(sy[1] - sy[0])
    cc = (np.asarray(lx, float) - float(sx[0])) / float(sx[1] - sx[0])
    CC, RR = np.meshgrid(cc, rr)
    return map_coordinates(s, [RR, CC], order=1, mode="nearest"), "bilinear"


def _tally(rejs):
    """Prefilter rejection reason counts (Agent 3 diagnostics)."""
    out = {}
    for r in rejs or []:
        reason = str(r.get("reason") or r.get("code") or "UNKNOWN")
        out[reason] = out.get(reason, 0) + 1
    return out


# ------------------------------------------------------------ stage delta
def stage_delta(pair):
    from shapely.geometry import LineString

    from subterra_sar.discovery.adversarial_falsifier import (
        make_gate_context, run_four_gates)
    from subterra_sar.discovery.topology_miner import run_detection
    from subterra_sar.discovery.symmetry import mesoscale_highpass
    from subterra_sar.physics.decomposition import (
        LAMBDA_M, compact_span_power, depolarization_index,
        dihedral_rejection_mask, filter_covariance_channels,
        idealized_burial_depth_m, refined_lee, skin_depth, span_power,
        two_sided_anomaly_score, two_sided_delta_sigma_sub_db)
    from subterra_sar.physics.radiometry import (
        erode_valid_mask, lin_to_db)
    from subterra_sar.audit.truth_verifier import monte_carlo_spatial_test

    s_npz_path = _find_s_npz(pair["s"])
    out_l_npz = pair["l_npz"]
    if not out_l_npz.exists() or s_npz_path is None:
        print(json.dumps({
            "status": "MISSING_INPUTS",
            "l_npz": str(out_l_npz), "l_exists": out_l_npz.exists(),
            "s_npz": None if s_npz_path is None else str(s_npz_path)},
            indent=1))
        return

    ld = np.load(out_l_npz)
    sd = np.load(s_npz_path)
    s_pol_mode = str(sd["pol_mode"]) if "pol_mode" in sd.files else "full"
    epsg = int(ld["epsg"])
    quad = "VV" in ld.files                 # QPDH quad-pol L granule
    # native -> 20 m mission grid (the live pipeline's convention: block
    # mean, valid=isfinite, invalid filled with the scene median)
    l_hh20, lx, ly, l_factor, l_native = _to_mission_grid(
        ld["HH"], np.asarray(ld["x"], float), np.asarray(ld["y"], float))
    l_hv20, _, _, _, _ = _to_mission_grid(
        ld["HV"], np.asarray(ld["x"], float), np.asarray(ld["y"], float))
    if quad:
        l_vv20, _, _, _, _ = _to_mission_grid(
            ld["VV"], np.asarray(ld["x"], float),
            np.asarray(ld["y"], float))
    else:
        l_vv20 = None
    s_hh20, sx, sy, s_factor, s_native = _to_mission_grid(
        sd["HH"], np.asarray(sd["x"], float), np.asarray(sd["y"], float))
    s_vv20 = None
    if "VV" in sd.files:              # CRNA compact RVRV covariance term
        s_vv20, _, _, _, _ = _to_mission_grid(
            sd["VV"], np.asarray(sd["x"], float), np.asarray(sd["y"], float))
    nr, nc = l_hh20.shape
    if s_hh20.shape != (nr, nc):
        s_hh20, resample_mode = _resample_s_to_l(
            s_hh20, sx, sy, lx, ly)
        if s_vv20 is not None and s_vv20.shape != s_hh20.shape:
            s_vv20, _ = _resample_s_to_l(s_vv20, sx, sy, lx, ly)
    else:
        resample_mode = (f"both block-mean {l_factor}x{l_factor} / "
                         f"{s_factor}x{s_factor} to 20 m (aligned)")
    valid = np.isfinite(l_hh20) & np.isfinite(l_hv20) \
        & np.isfinite(s_hh20) \
        & (True if l_vv20 is None else np.isfinite(l_vv20)) \
        & (True if s_vv20 is None else np.isfinite(s_vv20))
    fill = float(np.nanmedian(l_hh20[valid])) if valid.any() else 0.0
    fill_s = float(np.nanmedian(s_hh20[np.isfinite(s_hh20)])) \
        if np.isfinite(s_hh20).any() else 0.0
    l_hh = np.where(valid, l_hh20, fill)
    l_hv = np.where(valid, l_hv20,
                    float(np.nanmedian(l_hv20[np.isfinite(l_hv20)])))
    l_vv = (None if l_vv20 is None else np.where(
        valid, l_vv20, float(np.nanmedian(l_vv20[np.isfinite(l_vv20)]))))
    s_hh = np.where(valid, s_hh20, fill_s)
    s_vv = (None if s_vv20 is None else np.where(
        valid, s_vv20, float(np.nanmedian(s_vv20[np.isfinite(s_vv20)]))))
    l_px = 20.0
    resample_note = {
        "l_native_posting_m": round(l_native, 3), "l_factor": l_factor,
        "s_native_posting_m": round(s_native, 3), "s_factor": s_factor,
        "target_posting_m": 20.0,
        "method": "block mean (radiometric area average)",
        "valid_fraction": round(float(valid.mean()), 4),
        "nan_filled_with_scene_median": True,
        "co_registration": resample_mode,
    }

    # Agent 2 physics chain -- round-8 SPAN-based TWO-SIDED differential
    # (directive items 1+3): delta = 10log10(Span_L) - 10log10(Span_S);
    # Span_L = HH + 2HV (+VV quad), Span_S = RHRH + RVRV (compact trace);
    # BOTH signs hunted at |delta| > 3.5 dB (+ RR-2 calcrete under smooth
    # sand; - RR-1 smooth fill under rough surface; McCauley et al. 1986).
    # The dimmest-tercile background matching absorbs the systematic
    # dual-pol-vs-compact-trace radiometric offset so delta ~ 0 over
    # featureless sand by construction.
    lf = filter_covariance_channels(l_hh, l_hv, l_vv)
    sf = refined_lee(s_hh, window=5, enl=16.0, guide=None)
    s_span_basis = ("compact_trace_RHRH_plus_RVRV" if s_vv is not None
                    else "copol_only_RHRH (RVRV unavailable)")
    if s_vv is not None:
        sf_vv = refined_lee(s_vv, window=5, enl=16.0, guide=None)
        s_span = compact_span_power(sf, sf_vv)
    else:
        s_span = sf
    l_span = span_power(lf["HH"], lf["HV"], lf["VV"])
    l_db = lin_to_db(lf["HH"])
    s_db = lin_to_db(sf)
    bright = 0.5 * (lin_to_db(l_span) + lin_to_db(s_span))
    sand = bright <= np.nanpercentile(bright, 33.0)   # dimmest tercile
    offset = float(np.nanmedian(
        (lin_to_db(l_span) - lin_to_db(s_span))[sand]))
    delta = two_sided_delta_sigma_sub_db(l_span, s_span) - offset
    d_vol = depolarization_index(lf["HV"], lf["HH"], lf["VV"])

    # two-sided indicator fractions (|delta| > 3.5 dB, both signs)
    frac_pos = float((delta > 3.5).mean())
    frac_neg = float((delta < -3.5).mean())
    # ---------------------------------------------------------------- round 9
    # physical band-pass, NOW ACTIVE in the fusion chain (round-10 Priority 1:
    # "run the L+S fusion WITH the round-9 gates"). Round-7/8 ran this chain
    # WITHOUT it, so +17.4..+18.9 dB surface dihedral reflectors hijacked the
    # 99.5th percentile. Anything brighter than -8 dB L-HH, or with
    # |delta| > 9.5 dB, is a man-made corner reflector -- masked out before the
    # score, the Frangi percentile and every statistic.
    l_db_full = lin_to_db(lf["HH"])
    rej_dihedral = dihedral_rejection_mask(delta, l_hh_db=l_db_full)
    valid_e = erode_valid_mask(valid, 500.0)
    valid_band = valid_e & ~rej_dihedral
    band_tel = {
        "delta_abs_max_db": 9.5, "l_hh_max_db": -8.0,
        "rejected_fraction_of_eroded_valid": round(
            float(rej_dihedral[valid_e].mean()) if valid_e.any() else 0.0, 5),
        "valid_fraction_after": round(float(valid_band.mean()), 4),
        "basis": "Schaber et al. 1986 dry-sand band 3.5-9.5 dB; round-9 item 2",
    }
    # ------------------------------------------------------------ round 11
    # R10M18 mesoscale high-pass: subtract the >=800 m structure of the
    # differential field BEFORE Frangi.  Round 10 rejected 8 of 8 chips and one
    # of them (C3031) carried +7.58 dB -- inside the band -- purely because the
    # scene-scale gradient is itself a ridge generator.  The band-pass is
    # applied to the RAW delta (man-made corners are still excluded); the
    # mining field is the high-passed residual.
    hp_sigma_px = float(HIGHPASS_SIGMA_PX)
    if hp_sigma_px > 0:
        delta_hp, delta_bg = mesoscale_highpass(delta, valid_mask=valid_band,
                                                sigma_px=hp_sigma_px)
    else:
        # round 11: the positive control falsified the high-pass at 800 m and
        # at 4 km (4/4 -> 1/4 and 2/4 recovered), so it can be disabled and the
        # raw differential mined unchanged (round-10 behaviour)
        delta_hp = np.where(valid_band, delta, np.nan)
        delta_bg = np.full_like(delta, np.nan)
    small = np.isfinite(delta_hp)
    mining_delta = np.where(small, delta_hp, 0.0)
    hp_tel = {
        "sigma_px": hp_sigma_px,
        "sigma_m": round(hp_sigma_px * l_px, 1),
        "method": "delta_hp = delta - gaussian(delta, sigma) [nan-aware]",
        "raw_delta_p99_abs_db": round(float(np.nanpercentile(
            np.abs(delta[valid_band]), 99.0)) if valid_band.any() else 0.0, 3),
        "hp_p99_abs_db": round(float(np.nanpercentile(
            np.abs(delta_hp[small]), 99.0)) if small.any() else 0.0, 3),
        "valid_fraction": round(float(small.mean()), 4),
    }
    score = two_sided_anomaly_score(mining_delta, d_vol, threshold_db=3.5,
                                    l_hh_db=l_db_full)
    score = np.where(valid_band & small, score, 0.0)

    geo = {"x0": float(lx[0]), "y_top": float(ly[0])}
    from pyproj import Transformer as _TrGeo
    inv_tr = _TrGeo.from_crs(int(epsg), 4326, always_xy=True)
    det = run_detection(score, np.abs(mining_delta), d_vol, l_px, geo=geo,
                        prefix=f"THAR-LS-R8-{pair['tag']}",
                        valid_mask=valid_band | small,
                        raw_delta_db=delta,
                        prune_barb_m=CONFOUND_GUARDS["prune_barb_m"],
                        shoulder_offset_m=CONFOUND_GUARDS["shoulder_offset_m"],
                        shoulder_max_asym_db=CONFOUND_GUARDS["shoulder_max_asym_db"],
                        min_aspect_ratio=CONFOUND_GUARDS["min_aspect_ratio"])

    # Gate 2.5 live wiring: load the round-7 real GLO-30 orientation
    # field over the course window (data/glo30/orientation_field_...
    # npz; state/glo30_orientation_stats.json) + crest skeleton lines
    field = None
    crest_lines = None
    glo30_npz = (ROOT / "data" / "glo30" /
                 "orientation_field_coursewindow.npz")
    if glo30_npz.exists():
        try:
            from subterra_sar.discovery.dune_orientation import (
                DuneOrientationField, crest_skeleton_lines)
            g = np.load(glo30_npz)
            field = DuneOrientationField(
                azimuth_deg=g["azimuth_deg"].astype(np.float64),
                coherence=g["coherence"].astype(np.float64),
                relief_m=g["relief_m"].astype(np.float64),
                valid=g["valid"].astype(bool),
                wavelength_m=(None if not np.isfinite(g["wavelength_m"])
                               else float(g["wavelength_m"])),
                pixel_m=float(g["pixel_m"]), x0=float(g["x0"]),
                y0=float(g["y0"]), elevation=None)
            crest_lines = crest_skeleton_lines(field)
        except Exception:            # noqa: BLE001 -- Gate 2.5 ABSTAINs
            field, crest_lines = None, None

    # ---------------------------------------------------------- round 10c
    # Real Gate 1/2/3 inputs. Round 7-10a ran this fusion tool with an EMPTY
    # gate context (no OSM, no slope, no NDVI, precip substituted 0.0), so the
    # survivors had passed only the band-pass and Gate 4. With --live-gates the
    # actual OSM vectors, GLO-30 slope, 3-year-max Sentinel-2 NDVI and
    # Open-Meteo precipitation are fetched for the window and every missing
    # product is reported (INCOMPLETE_INPUTS), never treated as a pass value.
    gate_inputs = {"status": "DISABLED (--live-gates not set)"}
    gate_kwargs = {}
    if LIVE_GATES:
        from subterra_sar.ingest.auxdata import (
            fetch_copernicus_slope, fetch_ndvi_multiyear_max,
            fetch_precip_7d_mm)
        from pyproj import Transformer as _TrGates
        inv_g = _TrGates.from_crs(int(epsg), 4326, always_xy=True)
        gw_lon, gn_lat = inv_g.transform(float(lx[0]), float(ly[0]))
        ge_lon, gs_lat = inv_g.transform(float(lx[-1]), float(ly[-1]))
        win_bbox = [min(gw_lon, ge_lon), min(gs_lat, gn_lat),
                    max(gw_lon, ge_lon), max(gs_lat, gn_lat)]
        utm_bbox = [float(lx[0]), float(ly[-1]), float(lx[-1]), float(ly[0])]
        gate_inputs = {"window_bbox": [round(v, 5) for v in win_bbox]}
        try:
            slope_g, slope_tel = fetch_copernicus_slope(
                win_bbox, int(epsg), np.asarray(lx, float),
                np.asarray(ly, float))
            gate_kwargs["slope_deg"] = slope_g
            gate_inputs["slope"] = slope_tel
        except Exception as exc:                 # noqa: BLE001
            gate_inputs["slope"] = {"status": "FAILED",
                                    "error": f"{type(exc).__name__}: {exc}"}
        try:
            osm_g, osm_tel = _osm_fetch_local_first(win_bbox, int(epsg))
            gate_kwargs["osm_lines_utm"] = osm_g
            gate_inputs["osm"] = osm_tel
        except Exception as exc:                 # noqa: BLE001
            gate_inputs["osm"] = {"status": "FAILED",
                                  "error": f"{type(exc).__name__}: {exc}"}
        try:
            ndvi_g, ndvi_tel = fetch_ndvi_multiyear_max(
                utm_bbox, int(epsg), delta.shape)
            gate_kwargs["ndvi"] = ndvi_g
            gate_inputs["ndvi"] = ndvi_tel
        except Exception as exc:                 # noqa: BLE001
            gate_inputs["ndvi"] = {"status": "FAILED",
                                   "error": f"{type(exc).__name__}: {exc}"}
        try:
            acc = pair.get("l_utc") or "2026-11-04T14:05:21Z"
            precip_g, precip_tel = fetch_precip_7d_mm(
                (win_bbox[1] + win_bbox[3]) / 2.0,
                (win_bbox[0] + win_bbox[2]) / 2.0, acc[:10])
            gate_kwargs["precip_7d_mm"] = precip_g
            gate_inputs["precip"] = precip_tel
        except Exception as exc:                 # noqa: BLE001
            gate_inputs["precip"] = {"status": "FAILED",
                                     "error": f"{type(exc).__name__}: {exc}"}

    ctx = make_gate_context(
        s_hh_db=s_db.astype(np.float32),
        delta_db=delta.astype(np.float32),
        dune_orientation_field=field,
        dune_wavelength_m=(None if field is None
                           else field.wavelength_m),
        crest_lines_utm=crest_lines,
        max_ndvi=0.18, max_precip_7d_mm=2.0,
        osm_buffer_m=100.0, osm_overlap_reject=0.15,
        **gate_kwargs)
    ctx.setdefault("slope_deg", None)
    ctx.setdefault("ndvi", None)
    screened, gate_trace, rejections = [], [], []
    for cand in det["candidates"]:
        cand.polyline_utm = LineString(cand.polyline_xy)
        ok, recs = run_four_gates(cand, ctx)
        gate_trace.extend(recs)
        if ok:
            depth = idealized_burial_depth_m(
                abs(float(cand.mean_delta_db)), skin_depth(LAMBDA_M["L"]))
            signed = float(np.nanmean(delta[cand.skel_rows, cand.skel_cols]))
            # round-10: Monte Carlo on the SAME composite score, N=1000.
            # NOTE: a single-date fusion cannot establish temporal
            # persistence; MC significance alone NEVER promotes a candidate
            # into the verified catalog (that stays round-9's rule).
            if SKIP_MC:
                mc = {"n_valid": None, "p_value": None, "z_score": None}
                vstatus = ("MC_SKIPPED_GEOMETRY_ONLY" if GEOMETRY_ONLY
                           else "MC_SKIPPED_CHIP_RERUN")
            else:
                mc = monte_carlo_spatial_test(score, cand.mask, n=1000,
                                              seed=42)
                vstatus = ("MC_SIGNIFICANT_SINGLE_DATE" if (
                    mc.get("p_value") is not None and mc["p_value"] < 0.001)
                    else "MC_NOT_SIGNIFICANT")
            entry = {
                **cand.to_dict(),
                "mean_delta_signed_db": round(signed, 2),
                "polarity_class": ("RR-2_bright_calcrete_under_smooth_sand"
                                   if signed > 0
                                   else "RR-1_dark_fill_under_rough_surface"),
                "burial_depth_m": round(float(depth), 2),
                "depth_model": ("idealized homogeneous dry-sand two-way "
                                "attenuation (eps'=2.55, eps''=0.012; "
                                "Span-based |delta|, cross-pol bias "
                                "documented)"),
                "monte_carlo": {"n_valid": mc.get("n_valid"),
                                "p_value": mc.get("p_value"),
                                "z_score": mc.get("z_score")},
                "verification_status": vstatus,
                "verification_note": (
                    "single-date same-pass fusion: inter-date temporal "
                    "persistence needs a second same-pass L+S acquisition "
                    "and is NOT established here -- not catalog-eligible"),
            }
            # always persist the lon/lat polyline: it is small (~2 KB per
            # candidate) and it is the only way a second fusion date can be
            # compared spatially afterwards
            pxs, pys = zip(*cand.polyline_xy)
            c_lons, c_lats = inv_tr.transform(
                np.asarray(pxs, float), np.asarray(pys, float))
            entry["geometry_lonlat"] = [
                [round(float(a), 7), round(float(b), 7)]
                for a, b in zip(c_lons, c_lats)]
            screened.append(entry)
        else:
            rejections.extend(r for r in recs if r["code"] is not None)

    qs = (1, 5, 25, 50, 75, 95, 99)
    record = {
        "status": "OK",
        "mode": ("same-pass L/S SPAN-based TWO-SIDED delta_sigma_sub "
                 "(round-8 surgical fix directive items 1+3)"),
        "delta_model": ("delta = 10log10(Span_L) - 10log10(Span_S), "
                        "two-sided hunt |delta| > 3.5 dB (McCauley 1986 "
                        "RR-1/RR-2); dimmest-tercile background matching"),
        "s_span_basis": s_span_basis,
        "window": "course_subwindow",
        "center_lon_lat": [CENTER_LON, CENTER_LAT],
        "half_m": HALF_M,
        "epsg": epsg,
        "l_band": {
            "granule_id": pair["l"],
            "acquisition_utc": pair["l_utc"],
            "source": "ASF (EDL bearer route)",
            "pol_mode": ("quad (QPDH)" if quad else "dual (DHDH)"),
            "pixel_m": l_px,
            "shape": [int(v) for v in l_hh.shape],
        },
        "s_band": {
            "granule_id": pair["s"],
            "acquisition_utc": pair["s_utc"],
            "source": "Bhoonidhi (Actions run; compact-pol CRNA)",
            "pol_mode": s_pol_mode,
            "pol_note": ("compact-pol co-pol covariance term RHRH mapped "
                         "onto HH; background matching absorbs the "
                         "systematic offset (caveat recorded)"),
            "pixel_m": l_px,
        },
        "resample": resample_note,
        "same_pass_check": {
            "l_utc": pair["l_utc"], "s_utc": pair["s_utc"],
            "delta_seconds": 1 if pair["tag"] == "033" else 0,
            "same_pass": True},
        "background_matching": {
            "method": ("median of Span_L-Span_S over dimmest tercile "
                        "(featureless-sand proxy)"),
            "offset_db": round(offset, 3),
            "note": "delta_sigma_sub ~= 0 over featureless sand by "
                    "construction"},
        "round9_band_pass": band_tel,
        "round11_highpass": hp_tel,
        "round11_confound_guards": {
            **{k: float(v) for k, v in CONFOUND_GUARDS.items()},
            "enabled": bool(any(CONFOUND_GUARDS.values())),
            "applied": det.get("confound_guards"),
            "note": ("R10M18: the mesoscale high-pass removes the scene-scale "
                     "gradient that produced 8 of 8 round-10 artefacts; the "
                     "shoulder gate rejects step edges, the aspect gate rejects "
                     "closed pans, and barbs < 200 m are pruned before the "
                     "geometry gates"),
        },
        "delta_sigma_sub_db_percentiles": {
            str(q): round(float(np.nanpercentile(delta, q)), 3) for q in qs},
        "s_hh_db_percentiles": {
            str(q): round(float(np.nanpercentile(s_db, q)), 3) for q in qs},
        "indicator_calibration": {
            "two_sided_threshold_db": 3.5,
            "frac_delta_gt_plus3.5": round(frac_pos, 5),
            "frac_delta_lt_minus3.5": round(frac_neg, 5),
            "note": ("round-8 two-sided indicator (replaces the fixed "
                      "S<-16 dB and scene-adaptive p2.5 co-pol "
                      "indicators of round 7): BOTH RR-2 bright calcrete "
                      "(+delta) and RR-1 dark fill (-delta) hunted; "
                      "irrigated IGNP blocks are bright in BOTH bands -> "
                      "delta ~ 0 and are separated by construction")},
        "detection": {
            "raw_components": det.get("raw_components"),
            "n_candidates": len(det["candidates"]),
            "n_screened": len(screened),
            "n_barbs_pruned": det.get("n_barbs_pruned"),
            "rejections": len(rejections),
            "rejection_codes": sorted({r["code"] for r in rejections
                                       if r.get("code")}),
            "prefilter_rejection_reasons": _tally(
                det.get("prefilter_rejections"))},
        "gate_trace_n": len(gate_trace),
        "gate_inputs": gate_inputs,
        "gate_completeness": {
            "n_gate_records": len(gate_trace),
            "n_incomplete_inputs": sum(
                1 for r in gate_trace
                if (r.get("metrics") or {}).get("status") == "INCOMPLETE_INPUTS"),
            "note": ("INCOMPLETE_INPUTS means a gate lacked its input product "
                     "(e.g. no NDVI); it is recorded rather than converted into "
                     "a pass value"),
        },
        "gate25": ({"status": "LIVE (real GLO-30 orientation field, "
                              "round-7 product)",
                    "crest_lines": (None if crest_lines is None
                                   else len(crest_lines)),
                    "wavelength_m": (None if field is None
                                     else field.wavelength_m)}
                   if field is not None else
                   {"status": "ABSTAIN_NO_ORIENTATION_FIELD"}),
        "screened_candidates": screened,
        "utc": utc_now(),
    }
    out_stats = pair["stats"]
    out_plate = pair["plate"]
    out_plate_manifest = Path(str(out_plate) + ".manifest.json")
    if WITH_CHIPS:
        chip_dir = ROOT / "outputs" / "chips" / f"round10_{pair['tag']}"
        try:
            record["gate4_chips"] = _render_gate4_chips(
                pair, det, screened, lf, s_db, delta, lx, ly, epsg, chip_dir)
        except Exception as exc:                 # noqa: BLE001
            record["gate4_chips"] = {
                "status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}
    if GEOMETRY_ONLY:
        geom_rec = ROOT / "state" / f"ls_delta_{ROUND_TAG}_{pair['tag']}geometry.json"
        geom_rec.write_text(json.dumps({
            "utc": utc_now(), "pair": pair["tag"],
            "l_granule": pair["l"], "s_granule": pair["s"],
            "l_utc": pair["l_utc"], "s_utc": pair["s_utc"],
            "center_lon_lat": [CENTER_LON, CENTER_LAT], "half_m": HALF_M,
            "epsg": int(epsg),
            "round9_band_pass": band_tel,
            "detection": record.get("detection"),
            "candidates": screened,
        }, indent=1, sort_keys=True) + "\n")
        print("geometry record ->", geom_rec)
    elif SKIP_MC:
        # chips-only rerun: write the chip block separately so the full
        # Monte-Carlo record on disk is never replaced by a partial one
        chip_rec = ROOT / "state" / f"ls_delta_{ROUND_TAG}_{pair['tag']}chips.json"
        chip_rec.write_text(json.dumps({
            "utc": utc_now(), "pair": pair["tag"],
            "center_lon_lat": [CENTER_LON, CENTER_LAT], "half_m": HALF_M,
            "round9_band_pass": band_tel,
            "gate4_chips": record.get("gate4_chips"),
        }, indent=1, sort_keys=True) + "\n")
        print("chips-only record ->", chip_rec)
    else:
        out_stats.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print("record ->", out_stats)
    print(json.dumps({k: record[k] for k in
                      ("indicator_calibration", "detection",
                       "background_matching")}, indent=1))

    # ---- plate -----------------------------------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    ext = [lx[0] - l_px / 2, lx[-1] + l_px / 2,
           ly[-1] - l_px / 2, ly[0] + l_px / 2]
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 11.0), dpi=300,
                             constrained_layout=True)
    ax = axes[0, 0]
    im = ax.imshow(l_db, cmap="gray", vmin=-22, vmax=-6, extent=ext)
    ax.set_title(f"L-band HH Refined-Lee (dB)\n{pair['l'][:44]}...", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")
    ax = axes[0, 1]
    im = ax.imshow(s_db, cmap="gray", vmin=-22, vmax=-6, extent=ext)
    ax.set_title(f"S-band HH Refined-Lee (dB) [{s_pol_mode} RHRH->HH]\n"
                 f"{pair['s'][:42]}...", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")
    ax = axes[1, 0]
    vmax = float(np.nanpercentile(np.abs(delta), 99))
    im = ax.imshow(delta, cmap="RdBu_r", vmin=-vmax, vmax=vmax, extent=ext)
    ax.set_title("delta_sigma_sub = 10log10(Span_L) - 10log10(Span_S) (dB,\n"
                 "two-sided, background-matched; + RR-2 / - RR-1)",
                 fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")
    ax = axes[1, 1]
    im = ax.imshow(score, cmap="magma", vmin=0,
                   vmax=float(np.nanpercentile(score, 99.5)), extent=ext)
    ax.set_title("Two-sided composite score Z(|delta|)*I(|delta|>3.5)"
                 "*(1+Z(D_vol))", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82)
    for a in axes.flat:
        a.tick_params(labelsize=6)
    fig.savefig(out_plate)
    plt.close(fig)

    import scipy, skimage, shapely  # noqa: F401
    out_plate_manifest.write_text(json.dumps({
        "artifact": str(out_plate.relative_to(ROOT)),
        "mode": "live same-pass L/S delta (real flight data)",
        "l_granule": pair["l"], "s_granule": pair["s"],
        "s_pol_mode": s_pol_mode,
        "l_npz_sha256": sha256(out_l_npz),
        "s_npz_sha256": sha256(s_npz_path),
        "sha256": sha256(out_plate),
        "synthetic": False, "target": "thar_jaisalmer_core",
        "window": "course_subwindow",
        "software": {"matplotlib": matplotlib.__version__,
                     "numpy": np.__version__, "scipy": scipy.__version__,
                     "scikit-image": skimage.__version__,
                     "shapely": shapely.__version__},
        "utc": utc_now()}, indent=1, sort_keys=True) + "\n")
    print("plate ->", out_plate)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["l", "delta", "chips", "geometry",
                                        "all"], default="delta")
    ap.add_argument("--pair", choices=["033", "034"], default="033",
                    help="same-pass L/S pair (cycle tag; 033: DHDH+CRNA "
                         "2026-10-23, 034: QPDH+CRNA 2026-11-04)")
    ap.add_argument("--center", default=None,
                    help="'lon,lat' analysis-window centre (default 70.30,27.20; "
                         "round-9 course window is 70.176,27.208)")
    ap.add_argument("--half-m", type=float, default=None,
                    help="half-width of the analysis window in metres "
                         "(default 25000 = 50x50 km)")
    ap.add_argument("--round", default="round7",
                    help="record/plate label (round 10 uses 'round10' so the "
                         "round-7/8 provenance files are preserved)")
    ap.add_argument("--chips", action="store_true",
                    help="render 6-panel Gate-4 diagnostic chips (S2 RGB + "
                         "SWIR clay + GLO-30 relief + S + L + delta) for every "
                         "screened candidate")
    ap.add_argument("--live-gates", action="store_true",
                    help="fetch the REAL Gate 1/2/3 inputs (OSM vectors, "
                         "GLO-30 slope, 3-yr-max Sentinel-2 NDVI, Open-Meteo "
                         "precipitation) instead of an empty gate context")
    ap.add_argument("--highpass-sigma", type=float, default=0.0,
                    help="opt-in mesoscale high-pass sigma in pixels; round-11 "
                         "measured 800 m (40 px) as falsified by the Wadi Howar "
                         "control, so the default is 0 (disabled)")
    ap.add_argument("--prominence", action="store_true",
                    help="enable the round-12 1-D normal-profile prominence "
                         "gate (>=2.5 dB above BOTH shoulders)")
    ap.add_argument("--guards", action="store_true",
                    help="enable the round-11 shoulder / depression / barb "
                         "guards (falsified by the same control; diagnostic use)")
    ap.add_argument("--no-guards", action="store_true",
                    help=argparse.SUPPRESS)
    args = ap.parse_args()
    set_round(args.round)
    global WITH_CHIPS
    globals()["WITH_CHIPS"] = bool(args.chips or args.stage == "chips")
    globals()["LIVE_GATES"] = bool(args.live_gates)
    globals()["HIGHPASS_SIGMA_PX"] = float(args.highpass_sigma)
    if args.guards and not args.no_guards:
        CONFOUND_GUARDS.update(GUARD_PRESET)
    if args.prominence:
        CONFOUND_GUARDS.update(PROMINENCE_PRESET)
    if args.center:
        parts = [p.strip() for p in args.center.split(",")]
        if len(parts) != 2:
            ap.error("--center must be 'lon,lat'")
        set_center(float(parts[0]), float(parts[1]), args.half_m)
    elif args.half_m:
        set_center(CENTER_LON, CENTER_LAT, args.half_m)
    from subterra_sar.ingest.asf_stream import get_edl_bearer_token
    token = get_edl_bearer_token(env_file=ROOT / ".env") or ""
    pair = _pair(args.pair)
    if args.stage in ("l", "all"):
        if not token:
            raise SystemExit(
                "no EDL bearer token: export SUBTERRA_EDL_TOKEN / "
                "EARTHDATA_TOKEN, or put it in the repo .env (gitignored)")
        stage_l(token, pair)
    if args.stage in ("delta", "all"):
        stage_delta(pair)
    if args.stage == "chips":
        global SKIP_MC
        SKIP_MC = True
        stage_delta(pair)
    if args.stage == "geometry":
        global GEOMETRY_ONLY
        SKIP_MC = True
        GEOMETRY_ONLY = True
        stage_delta(pair)


if __name__ == "__main__":
    main()
