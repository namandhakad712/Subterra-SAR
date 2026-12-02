"""Round-10 tests -- Agent 8 4-tier persistent memory store."""
from __future__ import annotations

import json

import pytest

from subterra_sar.memory.store import MemoryStore, REQUIRED_TIERS


@pytest.fixture(scope="module")
def store():
    return MemoryStore()


def test_all_four_tiers_present(store):
    assert store.missing_tiers() == []
    assert len(REQUIRED_TIERS) == 4


def test_semantic_priors_are_the_frozen_round9_values(store):
    sem = store.semantic()
    assert sem["dry_sand_medium"]["skin_depth_L_m"] == 3.18
    assert sem["dry_sand_medium"]["skin_depth_S_m"] == 1.24
    band = sem["dihedral_band_pass"]
    assert (band["delta_sigma_sub_db_low"],
            band["delta_sigma_sub_db_high"]) == (3.5, 9.5)
    assert band["l_hh_max_db"] == -8.0
    # the calibrated in-scene S median, not the unverified -18 dB prior
    assert sem["s_band_scene_medians_db"]["thar_164_D_075_DHNA"] == -13.569
    assert sem["temporal_pairing_rule"]["strict_same_mode"] is True


def test_failure_registry_carries_rounds_6_to_9(store):
    reg = store.failure_registry()
    ids = [m["id"] for m in reg["mistakes"]]
    assert len(ids) >= 8
    assert {"R6M1", "R7M2", "R9M5", "R9M8"} <= set(ids)
    assert all(m["lesson"] and m["regression_gate"] for m in reg["mistakes"])
    status = {m["id"]: str(m.get("status")) for m in reg["mistakes"]}
    # the two config-hygiene rules were closed in round 10d (R9M8 frame note,
    # R9M9 duplicate max_ndvi); the evidence-based ones stay open
    assert status["R9M8"] == "closed"
    assert status["R9M9"] == "closed"
    assert status["R10M10"] == "open"      # L-only vs L-S corroboration
    assert status["R10M15"] == "open"      # cross-mode temporal confound
    assert status["R10M18"] == "open"      # Delta-sigma gradient-edge artefacts
    assert len(reg["invariants_non_negotiable"]) == 4


def test_episodic_matches_the_live_catalog(store):
    summary = store.episodic_summary()
    catalog = json.loads(
        (store.root.parents[1] / "catalog" / "verified_anomalies.geojson")
        .read_text(encoding="utf-8"))
    assert len(summary["verified"]) == len(catalog["features"]) == 6
    pc = summary["positive_control"]
    assert len(pc) == 1
    assert pc[0]["outcome"] == "PASS_WADI_HOWAR"
    assert pc[0]["recovered_features"] == 4
    assert all(r["p_value"] < 0.001 for r in summary["verified"])


def test_evolution_gate_requires_four_segments(store):
    evo = store.evolution()
    gate = evo["gate_positive_control"]
    assert ">= 4/4" in gate["required_recall"]
    assert "PASS" in gate["last_outcome"]
    assert evo["provenance"]["catalog_sha256"]
    assert len(evo["gate_false_positive_precision"]["controls"]) >= 4


def test_boot_context_is_complete_and_deterministic(store):
    a = store.boot_context()
    b = store.boot_context()
    assert a == b
    assert set(a) == {"priors", "rules", "open_rules", "invariants",
                      "genome", "episodic", "provenance"}
    assert len(a["provenance"]) == 4
    assert all(len(h) == 64 for h in a["provenance"].values())
    json.dumps(a)  # must be serialisable into an agent context


def test_missing_tier_fails_loudly(tmp_path):
    empty = MemoryStore(tmp_path)
    assert len(empty.missing_tiers()) == 4
    with pytest.raises(FileNotFoundError):
        empty.boot_context()
