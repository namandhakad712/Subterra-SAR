#!/usr/bin/env python3
"""Round-12 calibration (b): does the prominence gate reject the 8 Thar loci?

The gate must be right on BOTH sides: it must keep the Wadi Howar positive
control (calibration (a), tools/round11_control_a.py) and it must reject the 8
round-10 step-edge loci (calibration (b), this tool).

This tool rebuilds the exact 034 Delta-sigma field (same block-mean, same
dim-mest-tercile background matching, same band mask) and measures the 1-D
normal-profile prominence at the 8 reviewed loci, so the verdict is about the
gate rather than about a re-mine.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

L_NPZ = (ROOT / "data" / "live" /
         "NISAR_L2_PR_GCOV_034_164_D_075_2005_QPDH_A_20261104T140521_"
         "20261104T140556_P05036_N_F_J_001_course_subwindow_subtile.npz")
S_NPZ = (ROOT / "data" / "bhoonidhi" /
         "NISAR_S2_PR_GCOV_034_164_D_075_2500_CRNA_A_20261104T140521_"
         "20261104T140558_P00500_M_F_I_001_course_subwindow_subtile.npz")
PAIR = ROOT / "state" / "ls_delta_round10_034pair.json"
OUT = ROOT / "state" / "round12_calibration_prominence.json"
PIX = 20.0
THRESH = 2.5


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _block_mean(a, factor):
    import warnings
    a = np.asarray(a, np.float64)
    if factor <= 1 or a.size == 0:
        return a
    r = (a.shape[0] // factor) * factor
    c = (a.shape[1] // factor) * factor
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(a[:r, :c].reshape(r // factor, factor,
                                           c // factor, factor), axis=(1, 3))


def _axis_block_mean(v, factor):
    v = np.asarray(v, np.float64)
    if factor <= 1 or v.size == 0:
        return v
    n = (v.size // factor) * factor
    return v[:n].reshape(-1, factor).mean(axis=1)


def _to_20m(a, x, y):
    dx = float(np.median(np.diff(np.asarray(x, float))))
    f = max(1, int(round(PIX / dx)))
    return _block_mean(a, f), _axis_block_mean(x, f), _axis_block_mean(y, f), f, dx


def build_field():
    from subterra_sar.physics.decomposition import (
        compact_span_power, depolarization_index, dihedral_rejection_mask,
        filter_covariance_channels, refined_lee, span_power,
        two_sided_delta_sigma_sub_db)
    from subterra_sar.physics.radiometry import erode_valid_mask, lin_to_db

    ld = np.load(L_NPZ)
    sd = np.load(S_NPZ)
    l_hh, lx, ly, _, _ = _to_20m(ld["HH"], ld["x"], ld["y"])
    l_hv, _, _, _, _ = _to_20m(ld["HV"], ld["x"], ld["y"])
    quad = "VV" in ld.files
    l_vv = _to_20m(ld["VV"], ld["x"], ld["y"])[0] if quad else None
    s_hh, sx, sy, _, _ = _to_20m(sd["HH"], sd["x"], sd["y"])
    s_vv = _to_20m(sd["VV"], sd["x"], sd["y"])[0] if "VV" in sd.files else None

    valid = np.isfinite(l_hh) & np.isfinite(l_hv) & np.isfinite(s_hh)
    lf = filter_covariance_channels(
        np.where(valid, l_hh, np.nanmedian(l_hh[valid])),
        np.where(valid, l_hv, np.nanmedian(l_hv[valid])),
        None if l_vv is None else np.where(valid, l_vv, np.nanmedian(l_vv[valid])))
    sf = refined_lee(np.where(valid, s_hh, np.nanmedian(s_hh[valid])),
                     window=5, enl=16.0, guide=None)
    s_span = (compact_span_power(sf, refined_lee(
        np.where(valid, s_vv, np.nanmedian(s_vv[valid])), window=5,
        enl=16.0, guide=None)) if s_vv is not None else sf)
    l_span = span_power(lf["HH"], lf["HV"], lf["VV"])
    bright = 0.5 * (lin_to_db(l_span) + lin_to_db(s_span))
    sand = bright <= np.nanpercentile(bright, 33.0)
    offset = float(np.nanmedian(
        (lin_to_db(l_span) - lin_to_db(s_span))[sand]))
    delta = two_sided_delta_sigma_sub_db(l_span, s_span) - offset
    l_db = lin_to_db(lf["HH"])
    rej = dihedral_rejection_mask(delta, l_hh_db=l_db)
    band = erode_valid_mask(valid, 500.0) & ~rej
    return np.where(band, delta, np.nan), (float(lx[0]), float(ly[0])), int(ld["epsg"])


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--offset-m", type=float, default=160.0)
    ap.add_argument("--threshold-db", type=float, default=THRESH)
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    from pyproj import Transformer

    from subterra_sar.discovery.symmetry import normal_profile_prominence_db

    delta, _, epsg = build_field()
    tr = Transformer.from_crs(4326, epsg, always_xy=True)
    x0, y_top = None, None
    # pixel->metric anchor from the L grid (same convention as stage_delta)
    ld = np.load(L_NPZ)
    _, lx, ly, _, _ = _to_20m(ld["HH"], ld["x"], ld["y"])
    x0, y_top = float(lx[0]), float(ly[0])

    rec = json.loads(PAIR.read_text(encoding="utf-8"))
    rows, rejected = [], 0
    for cand in rec["screened_candidates"]:
        coords = cand["geometry_lonlat"]
        xs, ys = tr.transform([c[0] for c in coords], [c[1] for c in coords])
        rows_rc = [((y_top - y) / PIX - 0.5, (x - x0) / PIX - 0.5)
                   for x, y in zip(xs, ys)]
        res = normal_profile_prominence_db(delta, rows_rc, pixel_m=PIX,
                                           offset_m=args.offset_m,
                                           station_m=50.0)
        passed = bool(np.isfinite(res["median_prominence_db"])
                      and res["median_prominence_db"] >= args.threshold_db)
        rejected += 0 if passed else 1
        rows.append({
            "candidate_id": cand["candidate_id"],
            "verdict": "PASS" if passed else "REJECT",
            "median_prominence_db": (None if not np.isfinite(
                res["median_prominence_db"]) else
                round(res["median_prominence_db"], 2)),
            "center_db": round(res["center_db"], 2),
            "left_db": round(res["left_db"], 2),
            "right_db": round(res["right_db"], 2),
            "extrema_fraction": res["extrema_fraction"],
            "n_stations": res["n_stations"],
        })
    out = {
        "utc": utc_now(),
        "calibration": "b_thar_step_edges",
        "field": "034 same-pass Delta-sigma (L QPDH + S CRNA), signed",
        "threshold_db": args.threshold_db, "offset_m": args.offset_m,
        "station_m": 50.0,
        "n_loci": len(rows), "n_rejected": rejected,
        "all_rejected": rejected == len(rows) and len(rows) > 0,
        "verdict": ("PASS_REJECTS_ALL_8" if rejected == len(rows) and rows
                    else "FAIL"),
        "loci": rows,
    }
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                              encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("verdict", "n_rejected", "n_loci")},
                     indent=1))
    for r in rows:
        print(r["candidate_id"], r["median_prominence_db"], r["verdict"])
    print("record ->", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
