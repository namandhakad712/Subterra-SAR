"""Round-10: annotate the two Kutch catalog features with the dual-band verdict.

The round-9 catalog carries `depth_estimate_m: null` with the generic reason
"S-band grids absent from granule". Round 10 actually INVERTED the differential
for these two features and found it outside the physical penetration band, so
the reason becomes specific and evidence-backed. The geometry, gates, MC and
depth value are NOT changed -- only the explanatory provenance string.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog" / "verified_anomalies.geojson"
DEPTH = ROOT / "state" / "depth_inversion_round10_kutch.json"

NOTE = ("UNAVAILABLE - round-10 dual-band inversion at this footprint: "
        "L-S differential median {med} dB with only {band} of sampled pixels "
        "inside the 3.5-9.5 dB penetration band -> the differential does not "
        "support a burial-depth inversion (status {interp}); depth not "
        "published")


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    depth = json.loads(DEPTH.read_text(encoding="utf-8"))
    per = {f["candidate_id"]: f for f in depth["features"]}
    cat = json.loads(CAT.read_text(encoding="utf-8"))
    changed = []
    for feat in cat["features"]:
        cid = feat["properties"].get("candidate_id")
        d = per.get(cid)
        if not d or d.get("status") != "OK":
            continue
        feat["properties"]["depth_model"] = NOTE.format(
            med=d["median_abs_delta_db"], band=f"{d['in_band_fraction']:.3f}",
            interp=d["interpretation"])
        feat["properties"]["depth_inversion_round10"] = {
            "status": d["interpretation"],
            "median_abs_delta_sigma_sub_db": d["median_abs_delta_db"],
            "in_band_fraction": d["in_band_fraction"],
            "n_pixels": d["n_pixels"],
            "artifact": "state/depth_inversion_round10_kutch.json",
            "l_granule": depth["l_band"]["granule_id"],
            "s_granule": depth["s_band"]["granule_id"],
            "span_basis": depth["s_band"]["span_basis"],
        }
        changed.append(cid)
    CAT.write_text(json.dumps(cat, indent=1) + "\n", encoding="utf-8")
    sha = hashlib.sha256(CAT.read_bytes()).hexdigest()
    (ROOT / "catalog" / "verified_anomalies.geojson.manifest.json").write_text(
        json.dumps({
            "sha256": sha,
            "utc": utc_now(),
            "n_features": len(cat["features"]),
            "policy": "round-9 bars asserted over every feature; round-10 "
                      "dual-band inversion annotates the two Kutch features "
                      "(depth stays null by evidence, not by absence of data)",
        }, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"annotated": changed, "sha256": sha,
                      "n_features": len(cat["features"])}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
