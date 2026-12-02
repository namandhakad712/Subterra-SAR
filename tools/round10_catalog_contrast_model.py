"""Round-10d: label every catalog feature with the model behind its contrast.

Provenance defect found in the round-10 analysis: all six features carry a
property named `mean_delta_sigma_sub_db`, but the four Wadi Howar features were
verified in L-ONLY mode, where delta_sigma_sub (an L-minus-S differential) is
not observable at all -- that number is a two-sided L-HH local contrast. The
field is therefore labelled, per feature, with the contrast model actually used
(no value is changed).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog" / "verified_anomalies.geojson"

L_ONLY = ("L_ONLY_TWO_SIDED_local_contrast |L_HH_dB - local_median(2.5 km)| "
          "on a DHDH pair -- a SUSCEPTIBILITY surrogate, NOT a cross-frequency "
          "L-S differential (delta_sigma_sub unobservable)")
DUAL_DEPTH_TRIED = L_ONLY + ("; round-10 dual-band inversion attempted on a "
                             "same-date DHNA granule and found the differential "
                             "outside the 3.5-9.5 dB band")


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    cat = json.loads(CAT.read_text(encoding="utf-8"))
    changed = []
    for f in cat["features"]:
        p = f["properties"]
        p["contrast_model"] = (DUAL_DEPTH_TRIED if p.get(
            "depth_inversion_round10") else L_ONLY)
        p["contrast_property_semantics"] = (
            "mean_delta_sigma_sub_db is the mean of the contrast model named "
            "above, in dB (positive = brighter than the local background)")
        changed.append(p.get("candidate_id"))
    CAT.write_text(json.dumps(cat, indent=1) + "\n", encoding="utf-8")
    sha = hashlib.sha256(CAT.read_bytes()).hexdigest()
    (ROOT / "catalog" / "verified_anomalies.geojson.manifest.json").write_text(
        json.dumps({
            "sha256": sha, "utc": utc_now(),
            "n_features": len(cat["features"]),
            "policy": ("round-9 bars asserted; round-10 annotates the contrast "
                       "model per feature (L-only surrogate, not a cross-"
                       "frequency differential) and the Kutch dual-band "
                       "evidence"),
        }, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"annotated": changed, "sha256": sha}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
