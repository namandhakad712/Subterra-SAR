#!/usr/bin/env python3
"""Round-12: same-mode L persistence on two dates + one-date S-band penetration.

The round-12 policy decouples the two gates:
  * persistence  <- a 12- or 24-day same-mode (DHDH<->DHDH) L-band pair, mutual
    overlap >= 0.70 of the buffered centreline;
  * penetration  <- at least ONE co-registered Bhoonidhi S-band granule over the
    candidate footprint inside 3.5-9.5 dB (which is also where the depth comes
    from).

This tool runs the L-only two-sided chain (the same one the Wadi Howar control
uses) on both dates of a pair, with the validated prominence gate, then measures
mutual persistence and, for every persisting candidate, samples the co-registered
Delta-sigma field of the S-band date.

Usage:
    python tools/round12_lonly_persistence.py \
      --target thar_bikaner_kolayat --center 72.75,27.90 \
      --a-l data/live/kolayat_012_A_016_20261106_L_subtile.npz \
      --a-date 2026-11-06 \
      --b-l data/live/kolayat_012_A_016_20261118_L_subtile.npz \
      --b-date 2026-11-18 \
      --sband-subtile <11-18 S npz> --l-npz <11-18 L npz>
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
    return _block_mean(a, f), _abm(x, f), _abm(y, f), f


def l_only_field(npz_path, prominence_db=2.5, prominence_offset_m=1000.0,
                 prefix="KOL-L"):
    from subterra_sar.audit.truth_verifier import monte_carlo_spatial_test
    from subterra_sar.discovery.topology_miner import run_detection
    from subterra_sar.physics.decomposition import (
        depolarization_index, dihedral_rejection_mask,
        filter_covariance_channels, two_sided_local_contrast_db)
    from subterra_sar.physics.radiometry import (
        erode_valid_mask, lin_to_db, robust_zscore)

    d = np.load(npz_path)
    hh, x, y, f = _to_20m(d["HH"], d["x"], d["y"])
    hv, _, _, _ = _to_20m(d["HV"], d["x"], d["y"])
    valid = np.isfinite(hh) & np.isfinite(hv)
    lf = filter_covariance_channels(
        np.where(valid, hh, np.nanmedian(hh[valid])),
        np.where(valid, hv, np.nanmedian(hv[valid])))
    l_db = lin_to_db(lf["HH"])
    d_vol = depolarization_index(lf["HV"], lf["HH"], lf["VV"])
    ve = erode_valid_mask(valid, 500.0)
    contrast = two_sided_local_contrast_db(l_db, valid_mask=ve,
                                           window_m=2500.0, pixel_m=PIX)
    signed = two_sided_local_contrast_db(l_db, valid_mask=ve, window_m=2500.0,
                                         pixel_m=PIX, signed=True)
    rej = dihedral_rejection_mask(contrast, l_hh_db=l_db)
    band = ve & ~rej
    cf = np.where(band, contrast, np.nan)
    finite = np.isfinite(cf)
    if finite.sum() < 100:
        return {"status": "NO_VALID_PIXELS", "candidates": [], "geo": None}
    thr = max(3.5, float(np.nanpercentile(cf[finite], 97.0)))
    score = (robust_zscore(np.where(finite, cf, 0.0), mask=finite)
             * (np.where(finite, cf, 0.0) > thr)
             * (1.0 + robust_zscore(d_vol, mask=finite)))
    score = np.where(finite, score, 0.0)
    geo = {"x0": float(x[0]), "y_top": float(y[0])}
    det = run_detection(score, np.where(finite, cf, 0.0), d_vol, PIX, geo=geo,
                        prefix=prefix, valid_mask=finite, percentile=99.5,
                        sigmas=(1, 2, 4, 8, 16, 32, 64), closing_radius=2,
                        min_skeleton_path_km=1.5, min_candidate_length_km=2.0,
                        min_contrast_db=4.0, max_sinuosity=2.8,
                        min_sinuosity=1.15, min_curvature_std_deg=0.05,
                        min_rms_perp_dev_m=15.0,
                        raw_delta_db=np.where(finite, signed, np.nan),
                        min_normal_prominence_db=prominence_db,
                        prominence_offset_m=prominence_offset_m,
                        prominence_station_m=50.0)
    out = []
    for cand in det["candidates"]:
        mc = monte_carlo_spatial_test(score, cand.mask, n=1000, seed=42)
        out.append({
            "candidate_id": cand.candidate_id,
            "length_km": round(cand.length_km, 3),
            "sinuosity": round(cand.sinuosity, 4),
            "mean_contrast_db": round(cand.mean_delta_db, 2),
            "normal_prominence_db": (None if not np.isfinite(
                cand.normal_prominence_db) else
                round(cand.normal_prominence_db, 2)),
            "p_value": mc.get("p_value"),
            "polyline_xy": cand.polyline_xy,
        })
    return {
        "status": "OK",
        "n_raw": det["raw_components"],
        "n_candidates": len(det["candidates"]),
        "prefilter": {r["code"]: 1 for r in det["prefilter_rejections"]},
        "candidates": out,
        "geo": geo,
        "epsg": int(d["epsg"]),
    }


def _overlap_matrix(a, b, buffer_m=400.0):
    from shapely.geometry import LineString
    res = []
    bl = [LineString(c["polyline_xy"]).buffer(buffer_m) for c in b]
    for ca in a:
        la = LineString(ca["polyline_xy"])
        best = 0.0
        for bb in bl:
            frac = la.intersection(bb).length / max(la.length, 1e-9)
            best = max(best, frac)
        res.append(round(float(best), 3))
    return res


def sband_check(candidates, l_npz, s_npz, geo):
    """Sample Delta-sigma at each candidate's skeleton and report the band."""
    from subterra_sar.physics.decomposition import (
        compact_span_power, dihedral_rejection_mask, filter_covariance_channels,
        refined_lee, span_power, two_sided_delta_sigma_sub_db)
    from subterra_sar.physics.radiometry import lin_to_db

    ld = np.load(l_npz)
    sd = np.load(s_npz)
    lhh, _, _, _ = _to_20m(ld["HH"], ld["x"], ld["y"])
    lhv, _, _, _ = _to_20m(ld["HV"], ld["x"], ld["y"])
    shh, _, _, _ = _to_20m(sd["HH"], sd["x"], sd["y"])
    svv = _to_20m(sd["VV"], sd["x"], sd["y"])[0] if "VV" in sd.files else None
    valid = np.isfinite(lhh) & np.isfinite(lhv) & np.isfinite(shh)
    lf = filter_covariance_channels(
        np.where(valid, lhh, np.nanmedian(lhh[valid])),
        np.where(valid, lhv, np.nanmedian(lhv[valid])))
    sf = refined_lee(np.where(valid, shh, np.nanmedian(shh[valid])),
                     window=5, enl=16.0, guide=None)
    s_span = (compact_span_power(sf, refined_lee(
        np.where(valid, svv, np.nanmedian(svv[valid])), window=5, enl=16.0,
        guide=None)) if svv is not None else sf)
    l_span = span_power(lf["HH"], lf["HV"], lf["VV"])
    bright = 0.5 * (lin_to_db(l_span) + lin_to_db(s_span))
    sand = bright <= np.nanpercentile(bright, 33.0)
    offset = float(np.nanmedian((lin_to_db(l_span) - lin_to_db(s_span))[sand]))
    delta = two_sided_delta_sigma_sub_db(l_span, s_span) - offset
    rej = dihedral_rejection_mask(delta, l_hh_db=lin_to_db(lf["HH"]))

    out = []
    x0, y_top = geo["x0"], geo["y_top"]
    for c in candidates:
        vals = []
        for x, y in c["polyline_xy"]:
            r = int(round((y_top - y) / PIX - 0.5))
            cc = int(round((x - x0) / PIX - 0.5))
            if 0 <= r < delta.shape[0] and 0 <= cc < delta.shape[1]:
                if np.isfinite(delta[r, cc]) and not rej[r, cc]:
                    vals.append(float(delta[r, cc]))
        med = float(np.median(vals)) if vals else float("nan")
        in_band = bool(np.isfinite(med) and 3.5 <= abs(med) <= 9.5)
        out.append({
            "candidate_id": c["candidate_id"],
            "delta_sigma_sub_median_db": (None if not np.isfinite(med)
                                          else round(med, 2)),
            "n_pixels": len(vals),
            "in_penetration_band": in_band,
            "burial_depth_m": (round(abs(med) * 3.18 / 17.37, 2)
                               if in_band else None),
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--center", required=True)
    ap.add_argument("--a-l", required=True)
    ap.add_argument("--a-date", required=True)
    ap.add_argument("--b-l", required=True)
    ap.add_argument("--b-date", required=True)
    ap.add_argument("--sband-subtile", default=None)
    ap.add_argument("--l-npz", default=None)
    ap.add_argument("--prominence-db", type=float, default=2.5)
    ap.add_argument("--prominence-offset-m", type=float, default=1000.0)
    ap.add_argument("--min-overlap", type=float, default=0.70)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    a = l_only_field(args.a_l, args.prominence_db, args.prominence_offset_m,
                     prefix="KOL-A")
    b = l_only_field(args.b_l, args.prominence_db, args.prominence_offset_m,
                     prefix="KOL-B")
    rec = {
        "utc": utc_now(), "target": args.target,
        "center_lon_lat": [float(v) for v in args.center.split(",")],
        "dates": {"a": args.a_date, "b": args.b_date},
        "chain": ("L-only two-sided local contrast + prominence gate "
                  f"(>={args.prominence_db} dB at {args.prominence_offset_m} m)"),
        "date_a": {k: a[k] for k in ("status", "n_raw", "n_candidates")
                   if k in a},
        "date_b": {k: b[k] for k in ("status", "n_raw", "n_candidates")
                   if k in b},
        "prominence_gate": {"threshold_db": args.prominence_db,
                            "offset_m": args.prominence_offset_m},
    }
    if a.get("status") == "OK" and b.get("status") == "OK":
        ov = _overlap_matrix(a["candidates"], b["candidates"], 400.0)
        rows = []
        for c, o in zip(a["candidates"], ov):
            rows.append({"candidate_id": c["candidate_id"],
                         "length_km": c["length_km"],
                         "sinuosity": c["sinuosity"],
                         "prominence_db": c["normal_prominence_db"],
                         "p_value": c["p_value"],
                         "overlap_with_b": o,
                         "persists": bool(o >= args.min_overlap)})
        n_persist = sum(1 for r in rows if r["persists"])
        rec["persistence"] = {
            "min_overlap": args.min_overlap,
            "n_candidates_a": len(a["candidates"]),
            "n_candidates_b": len(b["candidates"]),
            "n_persisting": n_persist,
            "bidirectional": bool(
                n_persist > 0
                and n_persist == len(a["candidates"])
                and len(b["candidates"]) > 0),
            "rows": rows,
        }
        if args.sband_subtile and args.l_npz and n_persist:
            keep = [c for c, r in zip(a["candidates"], rows) if r["persists"]]
            rec["sband_penetration"] = sband_check(keep, args.l_npz,
                                                   args.sband_subtile,
                                                   a["geo"])
        else:
            rec["sband_penetration"] = ("NOT_EVALUATED: no persisting candidate "
                                        "or no S-band subtile supplied")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n",
                              encoding="utf-8")
    print(json.dumps({"out": args.out,
                      "a": rec["date_a"], "b": rec["date_b"],
                      "persistence": {k: v for k, v in
                                      (rec.get("persistence") or {}).items()
                                      if k != "rows"}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
