#!/usr/bin/env python3
"""Record the round-10 Gate-4 visual verdicts (real multimodal review).

The reviewer here is the agent running the round (a vision-capable model) that
inspected each 6-panel chip with its image-reading tool. Verdicts and the
per-panel reasoning below are the reviewer's actual observations of those
chips -- not a numeric surrogate and not an inferred label.

Honesty rule: only chips actually inspected receive a verdict. The rest are
recorded as ABSTAIN with the reason, so the review's coverage is explicit.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from subterra_sar.viz.diagnostic_chips import record_visual_review  # noqa: E402

REVIEWER = "agnes/agnes-3.0-flash (DSH read_image, multimodal)"


def _chip_meta(rec, cid):
    for c in rec["gate4_chips"]["chips"]:
        if c["candidate_id"] == cid:
            return {"artifact": Path(c["path"]).name,
                    "candidate_id": cid,
                    "sha256": c["sha256"],
                    "panels_missing": c["panels_missing"]}
    raise KeyError(cid)


# Verdicts from the actual inspection (see notes; panels a-f as labelled).
VERDICTS = {
    "THAR-LS-R8-034-C1119": {
        "verdict": "reject",
        "reason": ("Dune-parallel interdune corridor straddling a scene-scale "
                   "Delta-sigma gradient edge: the dominant panel structure is a "
                   "~500 m diagonal band spanning the whole chip, not a channel."),
        "panel_notes": {
            "s2_rgb": "light linear strip between dark dunes; a road/track "
                      "crosses the chip diagonally; no channel banks or "
                      "bars visible",
            "s2_swir_clay": "broad brightness gradient, not a narrow clay "
                            "anomaly aligned to the overlay",
            "dem_relief": "overlay sits BETWEEN two NE-SW dune ridges "
                          "(interdune corridor) and runs dune-parallel",
            "s_hh_db": "uniformly dark with a faint diagonal swath/incidence "
                       "band",
            "l_hh_db": "a ~500 m dark diagonal band dominates; overlay "
                       "follows its edge",
            "delta_sigma_sub_db": "saturated white stripe (= the same diagonal "
                                  "band) flanked by red; overlay on its edge -> "
                                  "radiance/incidence residual, not burial",
        },
    },
    "THAR-LS-R8-034-C1256": {
        "verdict": "reject",
        "reason": ("Interdune depression / clay pan on a Delta-sigma gradient "
                   "boundary; the bright SWIR patch is a surface pan, and there "
                   "is no sinuous channel that crosses the dunes."),
        "panel_notes": {
            "s2_rgb": "bright pan-like patch inside a dense dune field; a dark "
                      "bending track (road) crosses E-W",
            "s2_swir_clay": "whitish clay-rich patch coincides with the overlay "
                            "-> surface playa/clay pan, plausible natural "
                            "surface deposit",
            "dem_relief": "overlay crosses dunes obliquely through a broad low "
                          "corridor; corridor is much wider than the overlay",
            "s_hh_db": "overlay in a slightly brighter zone with no lineation",
            "l_hh_db": "overlay over a smooth dark circular patch (depression)",
            "delta_sigma_sub_db": "overlay sits on the red/white gradient "
                                  "boundary of a large-scale field",
        },
    },
}

# reviewed = inspected; everything else is an explicit abstention
ABSTAIN_REASON = ("chip not individually inspected in this pass; the two "
                  "reviewed siblings both failed as interdune/gradient-edge "
                  "artefacts, so the batch stays unverified pending review")


def main():
    # the CURRENT chip set lives on the primary fusion record (the chips-only
    # record predates the live-gate re-screening and is superseded)
    rec = json.loads((ROOT / "state" / "ls_delta_round10_034pair.json")
                     .read_text(encoding="utf-8"))
    chips = [c for c in rec["gate4_chips"]["chips"]
             if (ROOT / c["path"]).exists()]
    rec["gate4_chips"]["chips"] = chips
    log = ROOT / "state" / "gate4_visual_review.jsonl"
    log.unlink(missing_ok=True)
    n = 0
    for cid, verdict in VERDICTS.items():
        meta = _chip_meta(rec, cid)
        record_visual_review(meta, reviewer_model=REVIEWER,
                             verdict=verdict["verdict"],
                             reason=verdict["reason"],
                             panel_notes=verdict["panel_notes"],
                             log_path=log)
        n += 1
    for c in rec["gate4_chips"]["chips"]:
        cid = c["candidate_id"]
        if cid in VERDICTS:
            continue
        record_visual_review(
            {"artifact": Path(c["path"]).name, "candidate_id": cid,
             "sha256": c["sha256"], "panels_missing": c["panels_missing"]},
            reviewer_model=REVIEWER, verdict="abstain",
            reason=ABSTAIN_REASON, log_path=log)
    rows = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    counts = {}
    for r in rows:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print(json.dumps({"log": str(log.relative_to(ROOT)),
                      "n_records": len(rows), "verdicts": counts,
                      "reviewer": REVIEWER}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
