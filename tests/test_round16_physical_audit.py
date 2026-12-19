"""Round-16 physical falsification audit (R01-R18), modality firewall R15M3, and catalog integrity tests."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_round16_full_audit_csv_and_manifest():
    csv_path = ROOT / "catalog" / "round16_r01_r18_full_audit.csv"
    man_path = ROOT / "catalog" / "round16_r01_r18_full_audit.csv.manifest.json"
    assert csv_path.exists() and man_path.exists()
    man = json.loads(man_path.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(csv_path)
    assert man["synthetic"] is False
    assert man["n_rows"] == 18
    assert man["n_survivors_gates_1_to_4"] == 0
    assert man["n_promoted_to_verified_catalog"] == 0

    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    assert len(rows) == 18
    ids = [r["reach_id"] for r in rows]
    assert ids == [f"R{i:02d}" for i in range(1, 19)]

    by_id = {r["reach_id"]: r for r in rows}
    # Gate 1 OSM rejects exactly 6 reaches (R01, R02, R05, R07, R08, R09)
    g1_fail = {rid for rid, r in by_id.items() if r["gate1_pass_strict"] == "False"}
    assert g1_fail == {"R01", "R02", "R05", "R07", "R08", "R09"}
    # Gate 2 strict rejects R06 and R14
    g2_fail = {rid for rid, r in by_id.items() if r["gate2_pass_strict"] == "False"}
    assert g2_fail == {"R06", "R14"}
    # Gate 2.5 1 km flanking + periodicity flags all 4 Pugal interdune playas (R10-R13) plus R01, R15, R17
    for rid in ("R10", "R11", "R12", "R13", "R15", "R17"):
        assert by_id[rid]["gate25_1km_interdune_flag"] == "True"
    # Gate 3 3-year max NDVI < 0.18 rejects all 18 reaches
    assert sum(1 for r in rows if r["gate3_pass_018"] == "True") == 0
    assert sum(1 for r in rows if r["gate3_pass_repo_014"] == "True") == 0
    # Gate 4 visual rejects all 18 reaches and promotes 0
    assert all(r["gate4_visual_verdict"] == "REJECT" for r in rows)
    assert all(r["gate4_optically_invisible"] == "False" for r in rows)
    assert all(r["final_round16_verdict"] == "FALSIFIED" for r in rows)
    assert all(r["promoted_to_verified_catalog"] == "False" for r in rows)


def test_round16_gate4_visual_review_jsonl_zero_abstentions():
    jsonl_path = ROOT / "state" / "gate4_visual_review.jsonl"
    assert jsonl_path.exists()
    records = [json.loads(line) for line in jsonl_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(records) == 18
    ids = [r["reach_id"] for r in records]
    assert ids == [f"R{i:02d}" for i in range(1, 19)]
    for r in records:
        assert r["verdict"] in ("KEEP", "REJECT")
        assert r["verdict"] == "REJECT"
        assert r["optically_invisible"] is False
        assert len(r["evidence_notes"]) >= 40
        chip = ROOT / r["chip_path"]
        assert chip.exists() and chip.stat().st_size > 20_000


def test_round16_summary_plate_and_manifest():
    png = ROOT / "outputs" / "figures" / "round16_fig1_r01_r18_physical_falsification_plate.png"
    svg = ROOT / "outputs" / "figures" / "round16_fig1_r01_r18_physical_falsification_plate.svg"
    man_p = ROOT / "outputs" / "figures" / "round16_fig1_r01_r18_physical_falsification_plate.png.manifest.json"
    assert png.exists() and png.stat().st_size > 50_000
    assert svg.exists() and svg.stat().st_size > 50_000
    man = json.loads(man_p.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(png)
    assert man["svg_sha256"] == _sha256(svg)
    assert man["synthetic"] is False


def test_round16_failure_registry_modality_firewall_and_frozen_catalog():
    reg = yaml.safe_load((ROOT / "state" / "memory" / "3_failure_registry.yaml").read_text(encoding="utf-8"))
    by_id = {m["id"]: m for m in reg["mistakes"]}
    assert "R15M3" in by_id and "R16M1" in by_id
    assert "DEM" in by_id["R15M3"]["title"] and "leakage" in by_id["R15M3"]["title"].lower()
    assert by_id["R15M3"]["status"] == "open"
    assert by_id["R16M1"]["status"] == "open"
    assert len(reg["invariants_non_negotiable"]) == 4

    # Verified catalog strictly frozen at Round-9 (6 features, null depth estimates)
    va = json.loads((ROOT / "catalog" / "verified_anomalies.geojson").read_text(encoding="utf-8"))
    assert len(va["features"]) == 6
    assert all(f["properties"].get("depth_estimate_m") is None for f in va["features"])

    # Run manifest records Gen-2 retirement and 50 CMR L-band granules
    rm = json.loads((ROOT / "state" / "run_manifest.json").read_text(encoding="utf-8"))
    assert rm["round15_gen2"]["status"] == "RETIRED_MODALITY_LEAKAGE_R15M3"
    assert rm["round16_physical_audit"]["r01_r18_funnel"]["final_survivors"] == 0
    assert rm["round16_physical_audit"]["cmr_nisar_lband_total_granules"] == 50
