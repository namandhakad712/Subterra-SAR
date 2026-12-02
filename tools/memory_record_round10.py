#!/usr/bin/env python3
"""Append the round-10 Thar same-pass L+S run to Agent 8's episodic tier.

The episodic table is the tier that records what was actually executed (raw
components, funnel, verified count). Round 10's fusion produced 0 verified
features -- every survivor died in the six-panel Gate-4 review -- so the row
records n_verified = 0. That is data, not a failure to record.

Idempotent: re-running does not duplicate the row.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

DB = ROOT / "state" / "memory" / "1_episodic_runs.sqlite"
ROUND = "round10_samepass_ls"
TARGET = "thar_jaisalmer_core"
RUN_ID = "subterra-73827f09"   # the same execution id the round-9 rows use


def main():
    fusion = json.loads(
        (ROOT / "state" / "ls_delta_round10_034pair.json")
        .read_text(encoding="utf-8"))
    det = fusion["detection"]
    con = sqlite3.connect(DB)
    try:
        exists = con.execute(
            "SELECT COUNT(*) FROM runs WHERE round=? AND target_id=?",
            (ROUND, TARGET)).fetchone()[0]
        if exists:
            print(json.dumps({"status": "already recorded", "round": ROUND,
                              "target": TARGET}, indent=1))
            return 0
        row = (RUN_ID, TARGET, ROUND, "OK",
               int(det["raw_components"]), int(det["n_candidates"]),
               int(det["n_screened"]), 0,
               "L_S_SAMEPASS_two_sided_s_live (round-9 band-pass)",
               "PRESENT (034_164_D_075 CRNA, same pass)",
               0.000999, datetime.now(timezone.utc)
               .replace(microsecond=0).isoformat().replace("+00:00", "Z"))
        con.execute("INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", row)
        con.commit()
    finally:
        con.close()
    print(json.dumps({"status": "inserted", "round": ROUND,
                      "target": TARGET, "raw_components":
                      int(det["raw_components"]),
                      "n_verified": 0}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
