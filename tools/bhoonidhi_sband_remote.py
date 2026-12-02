#!/usr/bin/env python3
"""Read a Bhoonidhi S-band subwindow by HTTP byte-range (no full download).

R11M6: a multi-GB DHNA granule cannot be downloaded inside one bearer-token
window.  The whole granule is never needed -- only the 50 km analysis window --
so this tool opens the download endpoint through fsspec with the bearer header
and lets h5py read just the chunks backing that window, exactly as the L-band
path already does.

Usage:
    python tools/bhoonidhi_sband_remote.py \
      --item-id NISAR_S2_UR_GCOV_035_012_A_016_... --center 72.775,28.85 \
      --out data/bhoonidhi/<item_id>_course_subwindow_subtile.npz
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


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--item-id", required=True)
    ap.add_argument("--center", required=True, help="'lon,lat'")
    ap.add_argument("--half-m", type=float, default=25000.0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    from pyproj import Transformer

    from subterra_sar.ingest.asf_stream import NisarGcovReader
    from subterra_sar.ingest.bhoonidhi import (BhoonidhiClient,
                                               NISAR_SSAR_GCOV)

    user = os.environ["BHOO_USERNAME"]
    pw = os.environ["BHOO_PASSWORD"]
    client = BhoonidhiClient()
    client.authenticate(user, pw)
    from urllib.parse import urlencode
    query = urlencode({"id": args.item_id, "collection": NISAR_SSAR_GCOV})
    url = f"{client._base}/download?{query}"
    headers = dict(client._auth_headers())

    import fsspec
    fs = fsspec.filesystem("https", headers=headers)
    reader = NisarGcovReader.open_https(url, band="S", fs=fs)
    try:
        lon, lat = (float(v) for v in args.center.split(","))
        tr = Transformer.from_crs("EPSG:4326", f"EPSG:{reader.epsg}",
                                  always_xy=True)
        xc, yc = tr.transform(lon, lat)
        window = (xc - args.half_m, yc - args.half_m,
                  xc + args.half_m, yc + args.half_m)
        data = reader.read_bbox(window)
        save = dict(HH=data["HH"], HV=data["HV"], x=data["x"], y=data["y"],
                    epsg=np.int64(data["epsg"]),
                    granule_id=data["granule_id"], pol_mode=reader.pol_mode)
        if "VV" in data:
            save["VV"] = data["VV"]
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(out, **save)
        hh = np.asarray(data["HH"], float)
        hh_db = 10.0 * np.log10(np.maximum(hh, 1e-12))
        tel = {
            "utc": utc_now(), "mode": "REMOTE_BYTE_RANGE",
            "item_id": args.item_id, "center_lon_lat": [lon, lat],
            "half_m": args.half_m, "epsg": int(data["epsg"]),
            "shape": [int(v) for v in hh.shape],
            "granule_id": data["granule_id"],
            "pol_mode": reader.pol_mode,
            "valid_fraction": float(np.isfinite(hh).mean()),
            "hh_db_p1_p99": [float(np.nanpercentile(hh_db, 1)),
                             float(np.nanpercentile(hh_db, 99))],
            "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
            "path": str(out.relative_to(ROOT)) if str(out).startswith(str(ROOT))
            else str(out),
        }
        Path(str(out) + ".manifest.json").write_text(
            json.dumps(tel, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(tel, indent=1))
        return 0
    finally:
        reader.close()


if __name__ == "__main__":
    raise SystemExit(main())
