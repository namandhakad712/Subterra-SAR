"""Verify the 3-year-max Sentinel-2 NDVI product on the live STAC (Thar window)."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from subterra_sar.ingest.auxdata import fetch_ndvi_multiyear_max
from subterra_sar.ingest.glo30 import glo30_elevation_on_grid  # noqa: F401

# Thar course window, UTM 42N, 20 m grid (2500 x 2500)
X0, X1 = 616500.0 - 25000.0, 616500.0 + 25000.0
Y0, Y1 = 3018500.0 - 25000.0, 3018500.0 + 25000.0


def main():
    # coarse grid first (250 x 250) to keep the live read small
    ndvi, tel = fetch_ndvi_multiyear_max([X0, Y0, X1, Y1], 32642, (250, 250))
    print("status:", tel.get("status"))
    print("dates used:", len(tel.get("dates_used") or []))
    print("items found:", tel.get("items_found"))
    if tel.get("read_errors"):
        print("read errors:", tel["read_errors"][:3])
    if ndvi is not None:
        print("ndvi p50/p99/max:", round(float(np.nanpercentile(ndvi, 50)), 3),
              round(float(np.nanpercentile(ndvi, 99)), 3),
              round(float(np.nanmax(ndvi)), 3))
    return 0 if ndvi is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
