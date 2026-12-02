#!/usr/bin/env python3
"""Fetch ONE NISAR L2 GCOV subtile over a lon/lat window (EDL bearer route).

Generic Agent-1 helper (round 10, Priority 2): `tools/ls_delta_sigma.py` is
hardwired to the Thar L/S pairs, so it cannot fetch the Kutch or Wadi Howar
L-band granules needed for the dual-band depth inversion. This tool takes an
explicit granule and window and writes the same NPZ layout the rest of the
pipeline reads (HH, HV[, VV], x, y, epsg, granule_id) + a SHA-256 manifest.

Token: SUBTERRA_EDL_TOKEN / EARTHDATA_TOKEN from the environment, else the
repo `.env` (never printed, never written to any artifact).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def _token():
    tok = os.environ.get("SUBTERRA_EDL_TOKEN") or os.environ.get(
        "EARTHDATA_TOKEN")
    if tok:
        return tok.strip()
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith(("SUBTERRA_EDL_TOKEN=", "EARTHDATA_TOKEN=")):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--granule-id", required=True)
    ap.add_argument("--center", required=True, help="'lon,lat'")
    ap.add_argument("--half-m", type=float, default=25000.0)
    ap.add_argument("--band", default="L")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    from pyproj import Transformer

    from subterra_sar.ingest.asf_stream import (
        NisarGcovReader, build_edl_bearer_fs, edl_token_fingerprint,
    )

    tok = _token()
    if not tok:
        raise SystemExit("no EDL token (env SUBTERRA_EDL_TOKEN or repo .env)")
    lon, lat = [float(v) for v in args.center.split(",")]
    url = ("https://nisar.asf.earthdatacloud.nasa.gov/NISAR/"
           f"NISAR_L2_GCOV_V1/{args.granule_id}/{args.granule_id}.h5")
    fs = build_edl_bearer_fs(tok)
    reader = NisarGcovReader.open_https(url, band=args.band, fs=fs)
    try:
        tr = Transformer.from_crs("EPSG:4326", f"EPSG:{reader.epsg}",
                                  always_xy=True)
        xc, yc = tr.transform(lon, lat)
        window = (xc - args.half_m, yc - args.half_m,
                  xc + args.half_m, yc + args.half_m)
        data = reader.read_bbox(window)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        save = dict(HH=data["HH"], HV=data["HV"], x=data["x"], y=data["y"],
                    epsg=np.int64(data["epsg"]),
                    granule_id=data["granule_id"],
                    pol_mode=reader.pol_mode)
        for k in ("VV",):               # quad-pol covariance term
            if k in data:
                save[k] = data[k]
        np.savez_compressed(out, **save)
        hh = np.asarray(data["HH"], float)
        hh_db = 10.0 * np.log10(np.maximum(hh, 1e-12))
        import hashlib
        sha = hashlib.sha256(out.read_bytes()).hexdigest()
        info = {
            "artifact": str(out.relative_to(ROOT)) if out.is_relative_to(ROOT)
            else str(out),
            "granule_id": data["granule_id"],
            "granule_url": url,
            "band": args.band,
            "center_lon_lat": [lon, lat],
            "half_m": args.half_m,
            "epsg": int(data["epsg"]),
            "pol_mode": reader.pol_mode,
            "quad_pol": "VV" in save,
            "shape": [int(v) for v in hh.shape],
            "valid_fraction": float(np.isfinite(hh).mean()),
            "hh_db_p1_p99": [float(np.nanpercentile(hh_db, 1)),
                             float(np.nanpercentile(hh_db, 99))],
            "sha256": sha,
            "token_fingerprint": edl_token_fingerprint(tok),
            "utc": __import__("datetime").datetime.utcnow()
            .strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        Path(str(out) + ".manifest.json").write_text(
            json.dumps(info, indent=1, sort_keys=True) + "\n")
        print(json.dumps(info, indent=1))
    finally:
        reader.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
