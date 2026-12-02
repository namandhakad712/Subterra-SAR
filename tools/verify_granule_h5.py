#!/usr/bin/env python3
"""Check that a downloaded NISAR HDF5 granule is complete before reading it.

A truncated granule (interrupted Bhoonidhi transfer) fails h5py open with
"truncated file: eof = X, stored_eof = Y"; the sizes let you resume exactly.

Usage:
  python tools/verify_granule_h5.py data/bhoonidhi/<granule>.h5 [--pol]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import h5py

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("h5")
    ap.add_argument("--pol", action="store_true",
                    help="list polarimetric covariance datasets found")
    args = ap.parse_args()

    h5 = Path(args.h5)
    if not h5.is_absolute():
        h5 = ROOT / h5
    if not h5.exists():
        print(f"MISSING: {h5}")
        return 2
    print("path:", h5)
    print("size_GB:", round(h5.stat().st_size / 1e9, 3))
    try:
        with h5py.File(h5, "r") as f:
            names = []
            f.visit(lambda n: names.append(n))
            print("n_objects_visited:", len(names))
            if args.pol:
                pol = [n for n in names if any(
                    t in n.upper() for t in ("HHHH", "HVHV", "VVVV",
                                             "RHRH", "RVRV", "RHRV"))]
                for n in pol[:12]:
                    ds = f[n]
                    print(" ", n, ds.shape, ds.dtype)
        print("status: COMPLETE_AND_READABLE")
        return 0
    except OSError as exc:
        print("status: TRUNCATED_OR_UNREADABLE")
        print("error:", str(exc)[:240])
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
