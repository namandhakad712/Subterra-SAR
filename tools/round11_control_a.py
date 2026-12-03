#!/usr/bin/env python3
"""Round-11 CONTROL A -- does the R10M18 guard keep the Wadi Howar control?

Round 9 recovered 4 verified buried segments on the lower Wadi Howar
(151_D_079, 2026-10-22 DHDH) as the positive control that calibrates every
detection parameter.  Round 11 adds a mesoscale high-pass and a bilateral
shoulder gate; a guard that suppresses real buried channels as well as step
edges would be useless.  This tool re-runs the SAME L-only chain with the guards
on and measures how many of the 4 documented segments are recovered at
p < 0.001.

Acceptance (frozen, two-sided):
  * 4/4 recovered at p < 0.001  -> guard may be frozen for round-11 scans;
  * < 4/4                       -> the guard is NOT accepted; report the
                                   negative result and do not tune it until it
                                   passes (see HANDOFF_ROUND11.md).

Usage:
    python tools/round11_control_a.py [--npz PATH] [--highpass-sigma 40]
                                      [--no-guards]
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

DEFAULT_NPZ = ROOT / "data" / "live" / "sahara_151_D_079_20261022_L_subtile.npz"
OUT = ROOT / "state" / "round11_control_a_wadi_howar.json"
CATALOG = ROOT / "catalog" / "verified_anomalies.geojson"
TARGET = "sahara_selima_wadihowar"
PIXEL_M = 20.0


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _block_mean(a, factor):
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


def _to_20m(a, x, y):
    dx = float(np.median(np.diff(np.asarray(x, float))))
    factor = max(1, int(round(PIXEL_M / dx)))
    return _block_mean(a, factor), _axis_block_mean(x, factor), \
        _axis_block_mean(y, factor), factor, dx


def _catalog_segments(epsg):
    """The 4 verified Wadi Howar centerlines in the subtile CRS."""
    from pyproj import Transformer
    from shapely.geometry import LineString

    tr = Transformer.from_crs(4326, int(epsg), always_xy=True)
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    segs = []
    for f in cat["features"]:
        p = f["properties"]
        if p.get("target_id") != TARGET:
            continue
        coords = f["geometry"]["coordinates"]
        xs, ys = tr.transform([c[0] for c in coords], [c[1] for c in coords])
        segs.append({"candidate_id": p.get("candidate_id"),
                     "line": LineString(list(zip(xs, ys))),
                     "sinuosity": p.get("sinuosity"),
                     "delta_db": p.get("mean_delta_sigma_sub_db")})
    return segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", default=str(DEFAULT_NPZ))
    ap.add_argument("--highpass-sigma", type=float, default=40.0)
    ap.add_argument("--no-guards", action="store_true")
    ap.add_argument("--min-overlap", type=float, default=0.10)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--prune-barb-m", type=float, default=200.0,
                    help="0 disables skeleton barb pruning")
    ap.add_argument("--shoulder-max-asym-db", type=float, default=2.0,
                    help="0 disables the bilateral shoulder gate")
    ap.add_argument("--min-aspect", type=float, default=3.0,
                    help="0 disables the closed-depression gate")
    ap.add_argument("--prominence-db", type=float, default=0.0,
                    help="round-12 normal-profile prominence threshold (0=off)")
    ap.add_argument("--prominence-offset-m", type=float, default=160.0,
                    help="shoulder sampling offset for the prominence gate")
    args = ap.parse_args()

    from subterra_sar.audit.truth_verifier import monte_carlo_spatial_test
    from subterra_sar.discovery.symmetry import mesoscale_highpass
    from subterra_sar.discovery.topology_miner import run_detection
    from subterra_sar.physics.decomposition import (
        depolarization_index, dihedral_rejection_mask,
        filter_covariance_channels, two_sided_local_contrast_db)
    from subterra_sar.physics.radiometry import (
        erode_valid_mask, lin_to_db, robust_zscore)

    npz = Path(args.npz)
    if not npz.exists():
        print(json.dumps({"status": "MISSING_INPUTS", "npz": str(npz),
                          "hint": "python tools/nisar_l_subtile.py --granule-id "
                                  "<151_D_079 2026-10-22> --center 30.70,18.15 "
                                  "--out " + str(npz)}, indent=1))
        return 2

    d = np.load(npz)
    epsg = int(d["epsg"])
    quad = "VV" in d.files
    hh, x, y, factor, dx = _to_20m(d["HH"], d["x"], d["y"])
    hv, _, _, _, _ = _to_20m(d["HV"], d["x"], d["y"])
    lf = filter_covariance_channels(
        hh, hv, (_to_20m(d["VV"], d["x"], d["y"])[0] if quad else None))
    valid = np.isfinite(hh) & np.isfinite(hv)
    if valid.sum() < 100:
        print(json.dumps({"status": "MISSING_INPUTS",
                          "reason": "subwindow has < 100 valid pixels"}, indent=1))
        return 2
    fill = float(np.nanmedian(hh[valid]))
    hh_f = np.where(valid, hh, fill)
    hv_f = np.where(valid, hv, float(np.nanmedian(hv[np.isfinite(hv)])))
    vv_f = (None if lf["VV"] is None else
            np.where(valid, lf["VV"], float(np.nanmedian(lf["VV"]))))
    lf = filter_covariance_channels(hh_f, hv_f, vv_f)
    l_db = lin_to_db(lf["HH"])
    l_hh_raw = l_db
    d_vol = depolarization_index(lf["HV"], lf["HH"], lf["VV"])

    valid_e = erode_valid_mask(valid, 500.0)
    contrast_raw = two_sided_local_contrast_db(
        l_db, valid_mask=valid_e, window_m=2500.0, pixel_m=PIXEL_M)
    rej = dihedral_rejection_mask(contrast_raw, l_hh_db=l_hh_raw)
    valid_band = valid_e & ~rej

    sigma = float(args.highpass_sigma)
    if sigma > 0:
        contrast, _bg = mesoscale_highpass(contrast_raw, valid_mask=valid_band,
                                           sigma_px=sigma)
    else:
        contrast = np.where(valid_band, contrast_raw, np.nan)
    finite = np.isfinite(contrast)
    if not finite.any():
        print(json.dumps({"status": "MISSING_INPUTS",
                          "reason": "no finite contrast after guards"}, indent=1))
        return 2
    contrast_f = np.where(finite, contrast, 0.0)

    ind_thr = max(3.5, float(np.nanpercentile(contrast_f[finite], 97.0)))
    score = (robust_zscore(contrast_f, mask=finite)
             * (contrast_f > ind_thr)
             * (1.0 + robust_zscore(d_vol, mask=finite)))
    score = np.where(finite, score, 0.0)

    geo = {"x0": float(x[0]), "y_top": float(y[0])}
    guards = ({"prune_barb_m": 0.0, "shoulder_max_asym_db": 0.0,
               "min_aspect_ratio": 0.0} if args.no_guards else
              {"prune_barb_m": float(args.prune_barb_m),
               "shoulder_offset_m": 160.0,
               "shoulder_max_asym_db": float(args.shoulder_max_asym_db),
               "min_aspect_ratio": float(args.min_aspect),
               "min_normal_prominence_db": float(args.prominence_db),
               "prominence_offset_m": float(args.prominence_offset_m),
               "prominence_station_m": 50.0})
    det = run_detection(
        score, contrast_f, d_vol, PIXEL_M, geo=geo,
        prefix="SAHARA-R11", valid_mask=finite,
        percentile=99.5, sigmas=(1, 2, 4, 8, 16, 32, 64), closing_radius=2,
        min_skeleton_path_km=1.5, min_candidate_length_km=2.0,
        min_contrast_db=4.0, max_sinuosity=2.8,
        min_sinuosity=1.15, min_curvature_std_deg=0.05,
        min_rms_perp_dev_m=15.0, raw_delta_db=contrast_f, **guards)

    segments = _catalog_segments(epsg)
    from shapely.geometry import LineString
    recovered, overlaps = [], []
    for cand in det["candidates"]:
        mc = monte_carlo_spatial_test(score, cand.mask, n=1000, seed=42)
        line = LineString(cand.polyline_xy)
        hit = None
        for seg in segments:
            frac = float(seg["line"].intersection(
                line.buffer(max(cand.width_m / 2.0, 50.0))).length
                / max(seg["line"].length, 1e-9))
            if frac >= args.min_overlap:
                hit = {**{k: seg[k] for k in ("candidate_id", "sinuosity",
                                              "delta_db")},
                       "overlap_fraction": round(frac, 4)}
                break
        overlaps.append({
            "candidate_id": cand.candidate_id,
            "length_km": round(cand.length_km, 3),
            "sinuosity": round(cand.sinuosity, 4),
            "mean_contrast_db": round(cand.mean_delta_db, 2),
            "shoulder_asym_db": (None if not np.isfinite(cand.shoulder_asym_db)
                                 else round(cand.shoulder_asym_db, 2)),
            "aspect": round(cand.aspect, 3),
            "p_value": mc.get("p_value"),
            "matches_control": hit,
            "recovers_control_at_p001": bool(
                hit is not None and mc.get("p_value") is not None
                and mc["p_value"] < 0.001),
        })
        if hit is not None and mc.get("p_value") is not None \
                and mc["p_value"] < 0.001:
            recovered.append(hit["candidate_id"])

    recovered = sorted(set(recovered))
    n_expected = len(segments)
    accepted = len(recovered) == n_expected and n_expected > 0
    record = {
        "utc": utc_now(),
        "control": "A_lower_wadi_howar_151_D_079",
        "granule": npz.name,
        "npz": str(npz.relative_to(ROOT)),
        "epsg": epsg,
        "pixel_m": PIXEL_M,
        "native_posting_m": round(dx, 3),
        "block_factor": factor,
        "highpass": {"sigma_px": sigma, "sigma_m": round(sigma * PIXEL_M, 1)},
        "guards": guards,
        "indicator_threshold_db": round(ind_thr, 3),
        "valid_fraction": round(float(finite.mean()), 4),
        "detection": {
            "raw_components": det["raw_components"],
            "n_candidates": len(det["candidates"]),
            "n_barbs_pruned": det.get("n_barbs_pruned"),
            "prefilter_rejection_reasons": _tally(det["prefilter_rejections"]),
            "confound_guard_rejections": _tally(
                [r for r in det["prefilter_rejections"]
                 if r.get("stage") == "CONFOUND_GUARD"]),
        },
        "expected_control_features": [
            {k: s[k] for k in ("candidate_id", "sinuosity", "delta_db")}
            for s in segments],
        "n_expected": n_expected,
        "n_recovered_at_p001": len(recovered),
        "recovered_candidate_ids": recovered,
        "accepted": bool(accepted),
        "verdict": ("PASS_WADI_HOWAR_ROUND11" if accepted
                    else "FAIL_WADI_HOWAR_ROUND11_GUARD_NOT_ACCEPTED"),
        "candidates": overlaps,
        "note": ("Control A is the round-9 positive control re-run under the "
                 "round-11 high-pass + guards.  A guard that removes real buried "
                 "segments is rejected; the threshold is never re-tuned to make "
                 "it pass."),
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n",
                        encoding="utf-8")
    print(json.dumps({k: record[k] for k in
                      ("verdict", "n_expected", "n_recovered_at_p001",
                       "detection", "guards")}, indent=1))
    print("record ->", out_path)
    return 0 if accepted else 1


def _tally(rejs):
    out: dict[str, int] = {}
    for r in rejs:
        out[r.get("code")] = out.get(r.get("code"), 0) + 1
    return out


if __name__ == "__main__":
    raise SystemExit(main())
