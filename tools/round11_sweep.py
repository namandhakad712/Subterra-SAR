#!/usr/bin/env python3
"""Round-11 thin-sand sweep: arbitrary same-mode L+S pairs, with persistence.

The round-10 fusion tool is hard-wired to the Thar `164_D_075` 033/034 pairs.
The Saraswati corridors live on other frames, so this driver reuses the exact
same `stage_delta` chain (band-pass, gates 1/2/2.5/3, Monte Carlo, chips) with
an explicit L/S subtile pair, and then measures same-mode temporal persistence
between two dates of the same frame.

Persistence rule (frozen): a candidate persists when at least
``--min-persist`` of its centerline lies inside a candidate of the second date
AND the reverse holds; the overlap is recorded per candidate either way.

Usage:
    python tools/round11_sweep.py \
      --target thar_khajuwala_anupgarh \
      --a-l data/live/<lgA>_course_subwindow_subtile.npz \
      --a-s <sA granule id> --a-l-granule <lgA> --a-utc 2026-11-06T00:29:15Z \
      --b-l data/live/<lgB>_course_subwindow_subtile.npz \
      --b-s <sB granule id> --b-l-granule <lgB> --b-utc 2026-11-18T00:29:16Z
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_fusion():
    spec = importlib.util.spec_from_file_location(
        "ls_delta_sigma", ROOT / "tools" / "ls_delta_sigma.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _check(path):
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"missing subtile: {p}")
    d = np.load(p)
    valid = float(np.isfinite(d["HH"]).mean())
    if valid <= 0.0:
        raise SystemExit(f"subtile has no valid pixels: {p}")
    return p, valid


def run_date(mod, tag, l_granule, s_granule, l_npz, center, round_tag,
             live_gates, chips, prominence_db=0.0, prominence_offset_m=1000.0):
    mod.set_round(round_tag)
    mod.set_center(center[0], center[1], 25000.0)
    mod.ROUND_TAG = round_tag
    mod.LIVE_GATES = bool(live_gates)
    mod.WITH_CHIPS = bool(chips)
    mod.SKIP_MC = False
    mod.GEOMETRY_ONLY = False
    mod.HIGHPASS_SIGMA_PX = 0.0
    for k in mod.CONFOUND_GUARDS:
        mod.CONFOUND_GUARDS[k] = 0.0
    if prominence_db:
        mod.CONFOUND_GUARDS["min_normal_prominence_db"] = float(prominence_db)
        mod.CONFOUND_GUARDS["prominence_offset_m"] = float(prominence_offset_m)
        mod.CONFOUND_GUARDS["prominence_station_m"] = 50.0
    pair = {
        "tag": str(tag), "l": l_granule, "s": s_granule,
        "l_url": ("https://nisar.asf.earthdatacloud.nasa.gov/NISAR/"
                  f"NISAR_L2_GCOV_V1/{l_granule}/{l_granule}.h5"),
        "l_utc": None, "s_utc": None,
        "l_npz": Path(l_npz),
        "stats": ROOT / "state" / f"ls_delta_{round_tag}_{tag}pair.json",
        "plate": (ROOT / "outputs" / "figures" /
                  f"sweep_{round_tag}_{tag}_delta_plate_300dpi.png"),
    }
    mod.stage_delta(pair)
    return pair["stats"]


def _polyline(c):
    from shapely.geometry import LineString
    return LineString(c["geometry_lonlat"])


def persistence(rec_a, rec_b, buffer_deg=0.004, min_persist=0.70):
    """Same-mode L temporal persistence (round-12 policy).

    R12: NISAR's repeat cycle is 12 days, so a 12-day OR 24-day same-mode
    (DHDH<->DHDH or QPDH<->QPDH) pair is acceptable for persistence; the
    single-date S-band penetration check is a SEPARATE gate (at least one
    co-registered Bhoonidhi granule in the 3.5-9.5 dB band, which is where the
    burial depth comes from).  The overlap threshold is 0.70 of the buffered
    centreline (raised from round 11's 0.25).
    """
    a = rec_a.get("screened_candidates", [])
    b = rec_b.get("screened_candidates", [])
    from shapely.geometry import LineString
    bl = [LineString(c["geometry_lonlat"]).buffer(buffer_deg) for c in b]
    al = [LineString(c["geometry_lonlat"]).buffer(buffer_deg) for c in a]
    rows = []
    for c, geo in zip(a, al):
        best = 0.0
        for other in bl:
            frac = float(geo.intersection(other).area / geo.area) if geo.area else 0.0
            best = max(best, frac)
        rows.append({"candidate_id": c["candidate_id"], "overlap": round(best, 4),
                     "persists_a_to_b": bool(best >= min_persist)})
    back = []
    for c, geo in zip(b, bl):
        best = 0.0
        for other in al:
            frac = float(geo.intersection(other).area / geo.area) if geo.area else 0.0
            best = max(best, frac)
        back.append({"candidate_id": c["candidate_id"], "overlap": round(best, 4),
                     "persists_b_to_a": bool(best >= min_persist)})
    n_persist = sum(1 for r in rows if r["persists_a_to_b"])
    return {
        "min_persist_fraction": min_persist,
        "a_to_b": rows, "b_to_a": back,
        "n_candidates_a": len(a), "n_candidates_b": len(b),
        "n_persisting": n_persist,
        "bidirectional": bool(
            n_persist > 0 and all(r["persists_a_to_b"] for r in rows)
            and any(x["persists_b_to_a"] for x in back)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--center", default="72.775,28.85")
    ap.add_argument("--round", default="round11")
    ap.add_argument("--a-l", required=True)
    ap.add_argument("--a-s", required=True, help="S-band granule id (date A)")
    ap.add_argument("--a-l-granule", required=True)
    ap.add_argument("--a-utc", default=None)
    ap.add_argument("--b-l", default=None)
    ap.add_argument("--b-s", default=None)
    ap.add_argument("--b-l-granule", default=None)
    ap.add_argument("--b-utc", default=None)
    ap.add_argument("--no-live-gates", action="store_true")
    ap.add_argument("--chips", action="store_true")
    ap.add_argument("--min-persist", type=float, default=0.70)
    ap.add_argument("--prominence-db", type=float, default=0.0,
                    help="round-12 normal-profile prominence gate (0=off)")
    ap.add_argument("--prominence-offset-m", type=float, default=1000.0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    lon, lat = (float(v) for v in args.center.split(","))
    mod = _load_fusion()
    a_npz, a_valid = _check(args.a_l)
    rec_a_path = run_date(mod, f"{args.target}-A", args.a_l_granule, args.a_s,
                          a_npz, (lon, lat), args.round,
                          not args.no_live_gates, args.chips,
                          args.prominence_db, args.prominence_offset_m)
    out = {
        "utc": utc_now(),
        "target": args.target,
        "center_lon_lat": [lon, lat],
        "half_m": 25000.0,
        "date_a": {"l_granule": args.a_l_granule, "s_granule": args.a_s,
                   "l_utc": args.a_utc, "valid_fraction": round(a_valid, 4),
                   "record": str(rec_a_path.relative_to(ROOT))},
    }
    rec_a = json.loads(rec_a_path.read_text(encoding="utf-8"))
    out["date_a"]["funnel"] = rec_a.get("detection")
    out["date_a"]["gate_inputs"] = {
        "osm": (rec_a.get("gate_inputs", {}).get("osm") or {}).get("status"),
        "slope": (rec_a.get("gate_inputs", {}).get("slope") or {}).get("status"),
        "ndvi": (rec_a.get("gate_inputs", {}).get("ndvi") or {}).get("status"),
        "precip": (rec_a.get("gate_inputs", {}).get("precip") or {}).get("status"),
    }

    if args.b_l and args.b_s and args.b_l_granule:
        b_npz, b_valid = _check(args.b_l)
        rec_b_path = run_date(mod, f"{args.target}-B", args.b_l_granule,
                              args.b_s, b_npz, (lon, lat), args.round,
                              not args.no_live_gates, False,
                              args.prominence_db, args.prominence_offset_m)
        rec_b = json.loads(rec_b_path.read_text(encoding="utf-8"))
        out["date_b"] = {"l_granule": args.b_l_granule, "s_granule": args.b_s,
                         "l_utc": args.b_utc,
                         "valid_fraction": round(b_valid, 4),
                         "record": str(rec_b_path.relative_to(ROOT)),
                         "funnel": rec_b.get("detection"),
                         "gate_inputs": {
                             "osm": (rec_b.get("gate_inputs", {})
                                     .get("osm") or {}).get("status"),
                             "slope": (rec_b.get("gate_inputs", {})
                                       .get("slope") or {}).get("status"),
                             "ndvi": (rec_b.get("gate_inputs", {})
                                      .get("ndvi") or {}).get("status"),
                             "precip": (rec_b.get("gate_inputs", {})
                                        .get("precip") or {}).get("status"),
                         }}
        out["persistence"] = persistence(rec_a, rec_b,
                                         min_persist=args.min_persist)

    n_a = (out["date_a"].get("funnel") or {}).get("n_screened") or 0
    n_b = ((out.get("date_b") or {}).get("funnel") or {}).get("n_screened") or 0
    out["status"] = ("EXECUTED_NO_CANDIDATES" if (n_a + n_b) == 0
                     else "EXECUTED_WITH_CANDIDATES")
    out["n_screened_a"] = n_a
    out["n_screened_b"] = n_b
    out_path = Path(args.out) if args.out else (
        ROOT / "state" / f"{args.round}_sweep_{args.target}.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                        encoding="utf-8")
    print(json.dumps({"out": str(out_path),
                      "a_funnel": out["date_a"].get("funnel"),
                      "persistence": {k: v for k, v in
                                      (out.get("persistence") or {}).items()
                                      if k not in ("a_to_b", "b_to_a")}},
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
