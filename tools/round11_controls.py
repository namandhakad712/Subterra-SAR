#!/usr/bin/env python3
"""Collect the round-11 positive-control ladder into one auditable artifact.

The ladder is the whole scientific result of round 11: the round-9 chain
recovers 4/4 documented Wadi Howar segments, and every operator added in round
11 recovers fewer.  A guard is only admissible if it keeps 4/4, so each variant
is recorded with its numbers rather than summarised as "rejected".
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "state" / "round11_controls.json"

VARIANTS = [
    ("baseline_round9_chain", "state/round11_control_a_baseline_noguard.json"),
    ("highpass_800m", "state/round11_control_a_highpass_only.json"),
    ("highpass_800m_plus_guards", "state/round11_control_a_wadi_howar.json"),
    ("highpass_4km_plus_guards", "state/round11_control_a_hp200.json"),
    ("guards_all", "state/round11_control_a_guards_only.json"),
    ("shoulder_plus_aspect", "state/round11_control_a_shoulder_aspect.json"),
]


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    rows = []
    for name, rel in VARIANTS:
        p = ROOT / rel
        if not p.exists():
            rows.append({"variant": name, "status": "MISSING_ARTIFACT",
                         "artifact": rel})
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        det = d.get("detection") or {}
        rows.append({
            "variant": name,
            "artifact": rel,
            "highpass": d.get("highpass"),
            "guards": d.get("guards"),
            "n_expected": d.get("n_expected"),
            "n_recovered_at_p001": d.get("n_recovered_at_p001"),
            "recovered_ids": d.get("recovered_candidate_ids"),
            "n_candidates": det.get("n_candidates"),
            "raw_components": det.get("raw_components"),
            "n_barbs_pruned": det.get("n_barbs_pruned"),
            "confound_guard_rejections": det.get("confound_guard_rejections"),
            "prefilter_rejection_reasons": det.get("prefilter_rejection_reasons"),
            "accepted": bool(d.get("accepted")),
        })

    baseline = next((r for r in rows if r["variant"] == "baseline_round9_chain"),
                    {})
    base_n = baseline.get("n_recovered_at_p001") or 0
    verdicts = {}
    for r in rows:
        if r.get("status") == "MISSING_ARTIFACT":
            verdicts[r["variant"]] = "NOT_RUN"
            continue
        n = r.get("n_recovered_at_p001") or 0
        verdicts[r["variant"]] = ("ACCEPTED" if n == 4 and r["n_expected"] == 4
                                  else "REJECTED")

    record = {
        "utc": utc_now(),
        "control": "A_lower_wadi_howar_151_D_079",
        "granule": ("NISAR_L2_PR_GCOV_033_151_D_079_2005_DHDH_A_"
                    "20261022T162905_20261022T162940_P05036_N_F_J_001"),
        "criterion": ("recover 4/4 documented segments at p < 0.001; a variant "
                      "that recovers fewer is rejected and is never re-tuned "
                      "until it passes"),
        "baseline_recovered": base_n,
        "n_expected": 4,
        "variants": rows,
        "verdicts": verdicts,
        "accepted_operators": [k for k, v in verdicts.items() if v == "ACCEPTED"],
        "rejected_operators": [k for k, v in verdicts.items() if v == "REJECTED"],
        "conclusion": (
            "Every round-11 operator fails the frozen positive control: the "
            "800 m mesoscale high-pass recovers 1/4, the full guard set 0/4, "
            "shoulder+aspect 2/4 and the 4 km variant 2/4, against 4/4 for the "
            "round-9 chain. The Thar artefacts and the Wadi Howar channels are "
            "not separable by these frequency/geometry operators at the frozen "
            "thresholds, so the guards ship DISABLED (opt-in) and no round-11 "
            "discovery is promoted."),
        "note": ("This is a falsification, not a tuning problem: the acceptance "
                 "criterion was recorded before the variants were run."),
    }
    OUT.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n",
                   encoding="utf-8")
    print(json.dumps({"ladder": [(r["variant"], r.get("n_recovered_at_p001"))
                                 for r in rows],
                      "verdicts": verdicts}, indent=1))
    print("record ->", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
