#!/usr/bin/env python3
"""Round-13: Delta-sigma chain over a CROSS-FRAME L+S pair (common UTM grid).

Rounds 10-12 could only fuse an L and an S product from the same frame.  This
driver warps both onto one UTM grid (coreg.reproject_to_grid), then runs the
frozen round-9 band-pass, the validated round-12 prominence gate, the full gate
chain and N=1000 Monte Carlo -- so a same-pass pair whose L and S products come
from different tracks can be measured at all.

    python tools/round13_crossframe.py \
      --l-npz data/live/chandan_113_A_015_20261113_L_subtile.npz \
      --s-npz data/bhoonidhi/<113A015 S>_subtile.npz \
      --center 71.15,27.05 --target thar_jaisalmer_chandan_lathi \
      --out state/round13_target_a_ls.json
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

PIX = 20.0


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _block_mean(a, f):
    import warnings
    a = np.asarray(a, np.float64)
    if f <= 1 or a.size == 0:
        return a
    r = (a.shape[0] // f) * f
    c = (a.shape[1] // f) * f
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(a[:r, :c].reshape(r // f, f, c // f, f), axis=(1, 3))


def _abm(v, f):
    v = np.asarray(v, np.float64)
    if f <= 1 or v.size == 0:
        return v
    n = (v.size // f) * f
    return v[:n].reshape(-1, f).mean(axis=1)


def _to_20m(a, x, y):
    dx = float(np.median(np.diff(np.asarray(x, float))))
    f = max(1, int(round(PIX / dx)))
    return _block_mean(a, f), _abm(x, f), _abm(y, f)


def warp_to_l(npz, lx, ly, l_epsg, channels=("HH", "HV", "VV")):
    """Warp a subtile's channels onto the L grid (cross-frame co-registration)."""
    from subterra_sar.ingest.coreg import GridSpec, reproject_to_grid

    out = {}
    src_epsg = int(npz["epsg"])
    for k in channels:
        if k not in npz.files:
            continue
        arr, x, y = _to_20m(npz[k], npz["x"], npz["y"])
        src = GridSpec(epsg=src_epsg, x0=float(x[0]) - PIX / 2,
                       y_top=float(y[0]) + PIX / 2, pixel_m=PIX,
                       nx=int(x.size), ny=int(y.size))
        dst = GridSpec(epsg=int(l_epsg), x0=float(lx[0]) - PIX / 2,
                       y_top=float(ly[0]) + PIX / 2, pixel_m=PIX,
                       nx=int(lx.size), ny=int(ly.size))
        out[k] = reproject_to_grid(arr, src, dst)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--l-npz", required=True)
    ap.add_argument("--s-npz", required=True)
    ap.add_argument("--center", required=True)
    ap.add_argument("--target", default="thar_jaisalmer_chandan_lathi")
    ap.add_argument("--prefix", default="R13")
    ap.add_argument("--prominence-db", type=float, default=2.5)
    ap.add_argument("--prominence-offset-m", type=float, default=1000.0)
    ap.add_argument("--live-gates", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    from pyproj import Transformer
    from shapely.geometry import LineString

    from subterra_sar.audit.truth_verifier import monte_carlo_spatial_test
    from subterra_sar.discovery.adversarial_falsifier import (
        make_gate_context, run_four_gates)
    from subterra_sar.discovery.topology_miner import run_detection
    from subterra_sar.physics.decomposition import (
        compact_span_power, depolarization_index, dihedral_rejection_mask,
        filter_covariance_channels, refined_lee, span_power,
        two_sided_anomaly_score, two_sided_delta_sigma_sub_db)
    from subterra_sar.physics.radiometry import erode_valid_mask, lin_to_db

    ld = np.load(args.l_npz)
    sd = np.load(args.s_npz)
    l_hh, lx, ly = _to_20m(ld["HH"], ld["x"], ld["y"])
    l_hv, _, _ = _to_20m(ld["HV"], ld["x"], ld["y"])
    l_vv = _to_20m(ld["VV"], ld["x"], ld["y"])[0] if "VV" in ld.files else None
    l_epsg = int(ld["epsg"])
    s_w = warp_to_l(sd, lx, ly, l_epsg)

    valid = (np.isfinite(l_hh) & np.isfinite(l_hv)
             & np.isfinite(s_w["HH"]))
    if l_vv is not None and "VV" in s_w:
        valid &= np.isfinite(l_vv) & np.isfinite(s_w["VV"])
    lf = filter_covariance_channels(
        np.where(valid, l_hh, np.nanmedian(l_hh[valid])),
        np.where(valid, l_hv, np.nanmedian(l_hv[valid])),
        None if l_vv is None else np.where(valid, l_vv, np.nanmedian(l_vv[valid])))
    sf = refined_lee(np.where(valid, s_w["HH"], np.nanmedian(s_w["HH"][valid])),
                     window=5, enl=16.0, guide=None)
    s_span = (compact_span_power(
        sf, refined_lee(np.where(valid, s_w["VV"],
                                 np.nanmedian(s_w["VV"][valid])),
                        window=5, enl=16.0, guide=None))
        if "VV" in s_w else sf)
    l_span = span_power(lf["HH"], lf["HV"], lf["VV"])
    bright = 0.5 * (lin_to_db(l_span) + lin_to_db(s_span))
    sand = bright <= np.nanpercentile(bright, 33.0)
    offset = float(np.nanmedian((lin_to_db(l_span) - lin_to_db(s_span))[sand]))
    delta = two_sided_delta_sigma_sub_db(l_span, s_span) - offset
    l_db = lin_to_db(lf["HH"])
    rej = dihedral_rejection_mask(delta, l_hh_db=l_db)
    band = erode_valid_mask(valid, 500.0) & ~rej
    score = two_sided_anomaly_score(delta, depolarization_index(
        lf["HV"], lf["HH"], lf["VV"]), threshold_db=3.5, l_hh_db=l_db)
    score = np.where(band, score, 0.0)
    geo = {"x0": float(lx[0]), "y_top": float(ly[0])}
    det = run_detection(score, np.abs(np.where(band, delta, 0.0)),
                        depolarization_index(lf["HV"], lf["HH"], lf["VV"]),
                        PIX, geo=geo, prefix=args.prefix, valid_mask=band,
                        raw_delta_db=np.where(band, delta, np.nan),
                        min_normal_prominence_db=args.prominence_db,
                        prominence_offset_m=args.prominence_offset_m,
                        prominence_station_m=50.0)

    gate_inputs, gate_kwargs = {}, {}
    if args.live_gates:
        from subterra_sar.ingest.auxdata import (
            fetch_copernicus_slope, fetch_ndvi_multiyear_max,
            fetch_precip_7d_mm)
        from subterra_sar.ingest.osm_local import fetch_osm_lines_local
        inv = Transformer.from_crs(l_epsg, 4326, always_xy=True)
        w, n = inv.transform(float(lx[0]), float(ly[0]))
        e, s = inv.transform(float(lx[-1]), float(ly[-1]))
        bbox = [min(w, e), min(s, n), max(w, e), max(s, n)]
        utm = [float(lx[0]), float(ly[-1]), float(lx[-1]), float(ly[0])]
        try:
            g, t = fetch_copernicus_slope(bbox, l_epsg,
                                          np.asarray(lx), np.asarray(ly))
            gate_kwargs["slope_deg"] = g
            gate_inputs["slope"] = t.get("status", "OK")
        except Exception as exc:  # noqa: BLE001
            gate_inputs["slope"] = f"FAILED {type(exc).__name__}"
        try:
            g, t = fetch_osm_lines_local(bbox, l_epsg)
            gate_kwargs["osm_lines_utm"] = g
            gate_inputs["osm"] = t.get("status")
        except Exception as exc:  # noqa: BLE001
            gate_inputs["osm"] = f"FAILED {type(exc).__name__}"
        try:
            g, t = fetch_ndvi_multiyear_max(utm, l_epsg, delta.shape)
            gate_kwargs["ndvi"] = g
            gate_inputs["ndvi"] = t.get("status", "OK")
        except Exception as exc:  # noqa: BLE001
            gate_inputs["ndvi"] = f"FAILED {type(exc).__name__}"
        try:
            g, t = fetch_precip_7d_mm((bbox[1] + bbox[3]) / 2,
                                      (bbox[0] + bbox[2]) / 2,
                                      "2026-11-13")
            gate_kwargs["precip_7d_mm"] = g
            gate_inputs["precip"] = t.get("status", "OK")
        except Exception as exc:  # noqa: BLE001
            gate_inputs["precip"] = f"FAILED {type(exc).__name__}"

    ctx = make_gate_context(
        s_hh_db=lin_to_db(sf).astype(np.float32),
        delta_db=delta.astype(np.float32),
        max_ndvi=0.18, max_precip_7d_mm=2.0, osm_buffer_m=100.0,
        osm_overlap_reject=0.15, **gate_kwargs)
    ctx.setdefault("slope_deg", None)
    ctx.setdefault("ndvi", None)
    screened, trace = [], []
    for cand in det["candidates"]:
        cand.polyline_utm = LineString(cand.polyline_xy)
        ok, recs = run_four_gates(cand, ctx)
        trace.extend(recs)
        if not ok:
            continue
        mc = monte_carlo_spatial_test(score, cand.mask, n=1000, seed=42)
        screened.append({**cand.to_dict(),
                         "p_value": mc.get("p_value"),
                         "monte_carlo": {"n": 1000, **mc}})
    out = {
        "utc": utc_now(), "target": args.target,
        "center_lon_lat": [float(v) for v in args.center.split(",")],
        "chain": ("cross-frame L+S Delta-sigma: frozen round-9 band-pass + "
                  f"prominence {args.prominence_db} dB at "
                  f"{args.prominence_offset_m} m + gates + N=1000 MC"),
        "l_npz": str(Path(args.l_npz).name), "s_npz": str(Path(args.s_npz).name),
        "cross_frame": (Path(args.l_npz).name.split("_")[1]
                        != Path(args.s_npz).name.split("_")[3]
                        if "_" in Path(args.l_npz).name else None),
        "detection": {
            "raw_components": det["raw_components"],
            "n_candidates": len(det["candidates"]),
            "n_screened": len(screened),
            "n_barbs_pruned": det.get("n_barbs_pruned"),
            "prefilter_rejection_reasons": _tally(det["prefilter_rejections"]),
            "confound_guard_rejections": _tally(
                [r for r in det["prefilter_rejections"]
                 if r.get("stage") == "CONFOUND_GUARD"]),
        },
        "gate_inputs": gate_inputs,
        "gate_trace_n": len(trace),
        "n_incomplete_inputs": sum(
            1 for r in trace
            if (r.get("metrics") or {}).get("status") == "INCOMPLETE_INPUTS"),
        "screened_candidates": screened,
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                              encoding="utf-8")
    print(json.dumps({"out": args.out, "detection": out["detection"],
                      "gates": gate_inputs}, indent=1))
    return 0


def _tally(rejs):
    out = {}
    for r in rejs:
        out[r.get("code")] = out.get(r.get("code"), 0) + 1
    return out


if __name__ == "__main__":
    raise SystemExit(main())
