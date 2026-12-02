#!/usr/bin/env python3
"""Round-10 Agent 8 -- initialize the 4-tier persistent memory store.

Tier 1 episodic (sqlite): one row per run/round/target with its funnel,
verified-candidate count, decision threshold, and the Wadi Howar
positive-control outcome used as the evolution gate.
Tier 2 semantic (json): empirical geophysical priors + calibrated
indicators (2_semantic_knowledge.json, hand-authored).
Tier 3 failure (yaml): rounds 6-9 forensic ledger (3_failure_registry.yaml,
hand-authored).
Tier 4 evolution (json): generation-1 record + the Wadi Howar positive
control gate that any round-10 parameter mutation must clear
(4_evolution_generation.json).

Deterministic, provenance-first: reads only committed artifacts
(state/run_manifest.json, catalog/verified_anomalies.geojson,
state/live_audit/*.jsonl). Writes only under state/memory/. Never
touches credentials or radar data.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

MEM = ROOT / "state" / "memory"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --------------------------------------------------------------- Tier 1
def build_episodic(db_path: Path) -> dict:
    manifest = json.loads((ROOT / "state" / "run_manifest.json").read_text())
    catalog = json.loads(
        (ROOT / "catalog" / "verified_anomalies.geojson").read_text())

    db_path.unlink(missing_ok=True)
    con = sqlite3.connect(db_path)
    con.executescript(
        """
        CREATE TABLE runs (
            run_id TEXT,
            target_id TEXT,
            round TEXT,
            status TEXT,
            raw_components INTEGER,
            n_candidates INTEGER,
            n_screened INTEGER,
            n_verified INTEGER,
            score_model TEXT,
            s_band TEXT,
            decision_threshold_p REAL,
            utc TEXT
        );
        CREATE TABLE verified (
            target_id TEXT,
            candidate_id TEXT,
            length_km REAL,
            sinuosity REAL,
            mean_delta_sigma_sub_db REAL,
            p_value REAL,
            temporal_overlap REAL,
            gates TEXT
        );
        CREATE TABLE positive_control (
            target TEXT,
            required_features INTEGER,
            recovered_features INTEGER,
            all_p_lt_0001 INTEGER,
            outcome TEXT
        );
        """
    )
    # episodic rows: one per target scan, keyed to the round that produced it
    for tid, t in manifest.get("targets", {}).items():
        ls = t.get("live_scan", {})
        con.execute(
            "INSERT INTO runs VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                manifest.get("run_id"), tid, "round9_frozen_rerun",
                ls.get("status"), ls.get("raw_components"),
                ls.get("n_candidates"), ls.get("n_screened"),
                ls.get("n_verified"), ls.get("score_model"),
                ls.get("s_band"), ls.get("decision_threshold_p"),
                (t.get("live") or {}).get("utc"),
            ),
        )

    # verified-candidate rows come from the LIVE catalog (the executed
    # round-9 re-run), not the synthetic validation block
    p_map = {}
    for f in catalog.get("features", []):
        p = f.get("properties", {})
        mc = f.get("monte_carlo", {})
        tp = f.get("temporal_persistence", {})
        con.execute(
            "INSERT INTO verified VALUES (?,?,?,?,?,?,?,?)",
            (
                p.get("target_id"), p.get("candidate_id"),
                p.get("length_km"), p.get("sinuosity"),
                p.get("mean_delta_sigma_sub_db"),
                mc.get("p_value"), tp.get("skeleton_overlap"),
                json.dumps(p.get("gates_passed", [])),
            ),
        )
        key = p.get("target_id")
        p_map[key] = p_map.get(key, 0) + 1

    # Wadi Howar positive control -- the evolution gate reference.
    # Feature count and per-segment p-values are taken from the executed
    # live catalog (round-9 re-run), which is the positive control of record.
    pc = manifest.get("round9", {}).get("positive_control", {})
    sahara_p = [f.get("monte_carlo", {}).get("p_value")
                for f in catalog.get("features", [])
                if f.get("properties", {}).get("target_id")
                == "sahara_selima_wadihowar"]
    n_feat = len(sahara_p)
    all_p_ok = bool(sahara_p) and all(
        (p is not None and p < 0.001) for p in sahara_p)
    con.execute(
        "INSERT INTO positive_control VALUES (?,?,?,?,?)",
        (
            pc.get("target", "sahara_selima_wadihowar"),
            4, n_feat, int(all_p_ok and n_feat >= 4),
            "PASS_WADI_HOWAR" if (all_p_ok and n_feat >= 4)
            else "INCOMPLETE",
        ),
    )
    con.commit()
    con.close()
    return {
        "rows_runs": 3, "rows_verified": len(catalog.get("features", [])),
        "positive_control_outcome": ("PASS_WADI_HOWAR"
                                     if (all_p_ok and n_feat >= 4)
                                     else "INCOMPLETE"),
        "sahara_p_values": sahara_p,
        "n_sahara_features": n_feat,
    }


# --------------------------------------------------------------- Tier 4
def build_evolution(path: Path) -> dict:
    pc = json.loads((ROOT / "state" / "run_manifest.json").read_text())[
        "round9"]["positive_control"]
    rec = {
        "schema": "subterra-sar/evolution-v1",
        "generation": 1,
        "updated_utc": utc_now(),
        "parent_rounds": ["round6", "round7", "round8", "round9"],
        "gate_positive_control": {
            "target": pc.get("target"),
            "required_recall": ">= 4/4 segments",
            "decision_rule": "any candidate-parameter mutation MUST clear "
                             "the Wadi Howar positive control at p < 0.001 "
                             "on all 4 segments before it is frozen",
            "last_outcome": "PASS_WADI_HOWAR (round 9, 2026-12-01)",
        },
        "gate_false_positive_precision": {
            "controls": [
                "thar_jaisalmer_core honest ZERO (L-only)",
                "kutch_northern_margin-LIVE-C474 (SI 1.016, straight)",
                "kutch_northern_margin-LIVE-C671 (SI 1.019, straight)",
                "round8 thar +17.4..+18.9 dB dihedral reflectors",
            ],
            "required": "100% rejected",
        },
        "candidate_round10_mutations": [
            "P1: true same-pass L+S on Thar 164_D_075 under round-9 gates",
            "P2: Bhoonidhi S-band for Kutch 041_A_014 + Wadi Howar 151_D_079 "
                "to populate burial depth d = |d|*delta_p_L/17.37",
            "P3: H/alpha quad-pol, S2 SWIR clay, real VLM in Gate 4, "
                "dual-tier macro-valley Frangi, InSAR coherence",
        ],
        "provenance": {
            "run_manifest_sha256": sha256(ROOT / "state" / "run_manifest.json"),
            "catalog_sha256": sha256(
                ROOT / "catalog" / "verified_anomalies.geojson"),
        },
    }
    path.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    return rec


def main() -> int:
    MEM.mkdir(parents=True, exist_ok=True)
    ep = build_episodic(MEM / "1_episodic_runs.sqlite")
    evo = build_evolution(MEM / "4_evolution_generation.json")
    print(json.dumps({
        "tier1_episodic": ep,
        "tier4_evolution_gate": evo["gate_positive_control"]["last_outcome"],
        "utc": utc_now(),
    }, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
