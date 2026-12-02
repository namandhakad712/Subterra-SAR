"""Agent 8 -- 4-tier persistent memory (zero-amnesia boot protocol).

Tiers (state/memory/):
  1_episodic_runs.sqlite        append-only run telemetry (sqlite)
  2_semantic_knowledge.json     empirically calibrated geophysical priors
  3_failure_registry.yaml       rounds 6-9 anti-pattern ledger
  4_evolution_generation.json   active parameter genome + positive-control gate

Contract: the store is READ-ONLY at boot. It never invents a value: a tier
that is absent or malformed raises / is reported as missing, so a caller can
never silently run with a fabricated genome.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

REQUIRED_TIERS = (
    "1_episodic_runs.sqlite",
    "2_semantic_knowledge.json",
    "3_failure_registry.yaml",
    "4_evolution_generation.json",
)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class MemoryStore:
    """Boot-time loader for the 4-tier store under state/memory/."""

    def __init__(self, root=None):
        self.root = Path(root or Path(__file__).resolve().parents[3]
                         / "state" / "memory")

    # ------------------------------------------------------------- paths
    def path(self, name) -> Path:
        if name not in REQUIRED_TIERS:
            raise KeyError(f"unknown memory tier: {name!r}")
        return self.root / name

    def missing_tiers(self):
        return [t for t in REQUIRED_TIERS if not self.path(t).exists()]

    # ------------------------------------------------------------- tiers
    def semantic(self):
        return json.loads(self.path("2_semantic_knowledge.json")
                          .read_text(encoding="utf-8"))

    def failure_registry(self):
        import yaml
        return yaml.safe_load(
            self.path("3_failure_registry.yaml").read_text(encoding="utf-8"))

    def evolution(self):
        return json.loads(self.path("4_evolution_generation.json")
                          .read_text(encoding="utf-8"))

    def episodic(self, sql, params=()):
        con = sqlite3.connect(f"file:{self.path('1_episodic_runs.sqlite')}?mode=ro",
                              uri=True)
        try:
            con.row_factory = sqlite3.Row
            return [dict(r) for r in con.execute(sql, params).fetchall()]
        finally:
            con.close()

    def episodic_summary(self):
        runs = self.episodic("SELECT target_id, n_verified, score_model, "
                             "s_band, status FROM runs ORDER BY target_id")
        verified = self.episodic(
            "SELECT target_id, candidate_id, p_value, temporal_overlap "
            "FROM verified ORDER BY target_id, candidate_id")
        pc = self.episodic("SELECT * FROM positive_control")
        return {"runs": runs, "verified": verified,
                "positive_control": pc}

    # ------------------------------------------------------------- boot
    def boot_context(self):
        """The deterministic context every sub-agent boots with.

        Returns priors, anti-pattern rules, the active genome, the
        positive-control gate, and SHA-256 provenance for every tier.
        Raises if a tier is missing -- no silent partial boot.
        """
        missing = self.missing_tiers()
        if missing:
            raise FileNotFoundError(
                f"memory store incomplete, missing tiers: {missing}")
        sem = self.semantic()
        reg = self.failure_registry()
        evo = self.evolution()
        return {
            "priors": sem,
            "rules": [{"id": m["id"], "status": m["status"],
                       "lesson": m["lesson"], "gate": m["regression_gate"]}
                      for m in reg.get("mistakes", [])],
            "open_rules": [m["id"] for m in reg.get("mistakes", [])
                           if m.get("status") != "closed"],
            "invariants": reg.get("invariants_non_negotiable", []),
            "genome": {
                "generation": evo.get("generation"),
                "positive_control_gate": evo.get("gate_positive_control"),
                "false_positive_gate": evo.get("gate_false_positive_precision"),
                "mutations": evo.get("candidate_round10_mutations"),
            },
            "episodic": self.episodic_summary(),
            "provenance": {t: _sha256(self.path(t)) for t in REQUIRED_TIERS},
        }
