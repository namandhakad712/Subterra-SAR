#!/usr/bin/env python3
"""Round-10 Priority 2 driver -- dual-band burial depth for catalog features.

Given co-registered 20 m L-band and S-band subtiles over the SAME window, this
tool computes the round-9 two-sided Span differential

    delta = 10log10(Span_L) - 10log10(Span_S) - offset
    Span_L = HH + 2*HV (+ VV when quad)
    Span_S = HH + 2*HV   (DHNA dual-pol)  /  HH + VV (compact CRNA)

and inverts d = |delta| * 3.18 / 17.37 along each verified feature polyline.

Zero fabrication: without an S grid the run records status UNAVAILABLE and no
depth. Per-feature results carry the in-band fraction (3.5-9.5 dB), the pixel
count sampled, and the inversion assumptions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from subterra_sar.physics.depth import (  # noqa: E402
    delta_sigma_sub, invert_feature, span_2col,
)


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def to_20m(hh, hv, x, y, vv=None, target_m=20.0):
    """Block-mean native grids to the 20 m mission grid."""
    from ls_delta_sigma import _axis_block_mean, _block_mean
    dx = float(np.median(np.diff(np.asarray(x, float))))
    factor = max(1, int(round(target_m / dx)))
    out = {"HH": _block_mean(hh, factor), "HV": _block_mean(hv, factor),
           "x": _axis_block_mean(np.asarray(x, float), factor),
           "y": _axis_block_mean(np.asarray(y, float), factor),
           "factor": factor, "native_m": dx}
    out["VV"] = None if vv is None else _block_mean(vv, factor)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--l-npz", required=True)
    ap.add_argument("--s-npz", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--catalog", default=str(ROOT / "catalog" /
                                             "verified_anomalies.geojson"))
    ap.add_argument("--out", default=str(ROOT / "state" /
                                         "depth_inversion_round10.json"))
    ap.add_argument("--background", choices=["median", "dimmest"],
                    default="dimmest")
    args = ap.parse_args()

    ld = np.load(args.l_npz)
    sd = np.load(args.s_npz)
    L = to_20m(ld["HH"], ld["HV"], ld["x"], ld["y"],
               ld["VV"] if "VV" in ld.files else None)
    S = to_20m(sd["HH"], sd["HV"], sd["x"], sd["y"],
               sd["VV"] if "VV" in sd.files else None)
    if L["HH"].shape != S["HH"].shape:
        raise SystemExit(
            f"grid mismatch: L {L['HH'].shape} vs S {S['HH'].shape} "
            "(extract both subtiles over the SAME window/centre)")

    span_l = span_2col(L["HH"], L["HV"])
    span_s = (span_2col(S["HH"], S["HV"]) if S["VV"] is None
              else np.asarray(S["HH"], float) + np.asarray(S["VV"], float))
    delta, offset = delta_sigma_sub(span_l, span_s, background=args.background)
    s_basis = ("dual_pol_HH_plus_2HV (DHNA)" if S["VV"] is None
               else "compact_trace_HH_plus_VV (CRNA)")

    from pyproj import Transformer
    epsg = int(ld["epsg"])
    fwd = Transformer.from_crs(4326, epsg, always_xy=True)
    x0 = float(L["x"][0])
    y_top = float(L["y"][0])
    px = 20.0

    catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8"))
    out = {"utc": utc_now(), "target": args.target,
           "mode": "round10 dual-band burial-depth inversion",
           "status": "OK",
           "l_band": {"npz": str(Path(args.l_npz).name),
                      "granule_id": str(ld["granule_id"]),
                      "sha256": sha256(args.l_npz),
                      "pol_mode": (str(ld["pol_mode"])
                                   if "pol_mode" in ld.files else "unknown"),
                      "epsg": epsg,
                      "native_posting_m": L["native_m"],
                      "factor": L["factor"], "shape": list(L["HH"].shape)},
           "s_band": {"npz": str(Path(args.s_npz).name),
                      "granule_id": str(sd["granule_id"]),
                      "sha256": sha256(args.s_npz),
                      "pol_mode": (str(sd["pol_mode"])
                                   if "pol_mode" in sd.files else "unknown"),
                      "span_basis": s_basis,
                      "native_posting_m": S["native_m"],
                      "factor": S["factor"]},
           "differential": {"offset_db": round(float(offset), 3),
                            "background": args.background,
                            "percentiles_db": {
                                str(q): round(float(np.nanpercentile(delta, q)), 3)
                                for q in (1, 5, 25, 50, 75, 95, 99)}},
           "features": []}

    for feat in catalog.get("features", []):
        props = feat.get("properties", {})
        if props.get("target_id") != args.target:
            continue
        coords = feat["geometry"]["coordinates"]
        xs, ys = fwd.transform([c[0] for c in coords], [c[1] for c in coords])
        cols = np.round((np.asarray(xs) - x0) / px).astype(int)
        rows = np.round((y_top - np.asarray(ys)) / px).astype(int)
        ok = ((rows >= 0) & (rows < delta.shape[0])
              & (cols >= 0) & (cols < delta.shape[1]))
        if ok.sum() < 5:
            out["features"].append({
                "candidate_id": props.get("candidate_id"),
                "status": "OUTSIDE_WINDOW",
                "n_pixels_in_window": int(ok.sum())})
            continue
        res = invert_feature(delta, rows[ok], cols[ok])
        out["features"].append({
            "candidate_id": props.get("candidate_id"),
            "component_id": props.get("component_id"),
            "length_km": props.get("length_km"),
            "sinuosity": props.get("sinuosity"),
            "mean_delta_sigma_sub_db_L_only": props.get(
                "mean_delta_sigma_sub_db"),
            "n_pixels_in_window": int(ok.sum()),
            **res,
        })

    n_ok = sum(1 for f in out["features"] if f.get("status") == "OK")
    out["summary"] = {"n_features": len(out["features"]), "n_depths": n_ok,
                      "note": ("depth is an IDEALIZED homogeneous dry-sand "
                               "estimate (Schaber 1986 imaging depth is "
                               "0.8-2.5 m); a depth beyond ~2.5 m means the "
                               "residual differential is not purely burial "
                               "attenuation and must be read as an upper "
                               "bound, not a measurement")}
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    Path(str(outp) + ".manifest.json").write_text(json.dumps({
        "artifact": outp.name, "sha256": sha256(outp), "utc": utc_now(),
        "l_npz": str(Path(args.l_npz).name),
        "s_npz": str(Path(args.s_npz).name),
        "synthetic": False, "target": args.target,
    }, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"out": str(outp), "summary": out["summary"],
                      "features": [{k: f.get(k) for k in
                                    ("candidate_id", "status", "depth_m",
                                     "depth_iqr_m", "in_band_fraction",
                                     "median_abs_delta_db", "interpretation")}
                                   for f in out["features"]]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
