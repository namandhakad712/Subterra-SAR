"""Round-15 / Generation-2 multi-modal audit, provenance, and anti-regression tests."""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_round15_glo30_gate2_audit_csv_and_manifest():
    csv_path = ROOT / "catalog" / "round15_glo30_gate2_audit.csv"
    man_path = ROOT / "catalog" / "round15_glo30_gate2_audit.csv.manifest.json"
    assert csv_path.exists() and man_path.exists()
    man = json.loads(man_path.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(csv_path)
    assert man["synthetic"] is False

    rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
    assert len(rows) == 18
    loose = [r for r in rows if r["gate2_pass_loose"] == "True"]
    strict = [r for r in rows if r["gate2_pass_strict"] == "True"]
    assert len(loose) == 17
    assert len(strict) == 16

    by_id = {r["reach_id"]: r for r in rows}
    assert by_id["R14"]["gate2_pass_loose"] == "False"
    assert by_id["R14"]["gate2_pass_strict"] == "False"
    assert float(by_id["R14"]["tpi_500m"]) > 2.5
    assert by_id["R06"]["gate2_pass_loose"] == "True"
    assert by_id["R06"]["gate2_pass_strict"] == "False"
    for rid in ("R10", "R11", "R12", "R13"):
        assert by_id[rid]["gate2_pass_strict"] == "True"
        assert float(by_id[rid]["tpi_500m"]) < -4.0


def test_round15_figures_and_sha256_manifests():
    for stem in (
        "round15_fig1_kutch_domain_shift_polsar_dem",
        "round15_fig2_thar_r14_glo30_gate2_audit",
    ):
        png_file = ROOT / "outputs" / "figures" / f"{stem}.png"
        svg_file = ROOT / "outputs" / "figures" / f"{stem}.svg"
        man_file = ROOT / "outputs" / "figures" / f"{stem}.png.manifest.json"
        assert png_file.exists() and png_file.stat().st_size > 10_000
        assert svg_file.exists() and svg_file.stat().st_size > 5_000
        assert man_file.exists()
        meta = json.loads(man_file.read_text(encoding="utf-8"))
        assert meta["sha256"] == _sha256(png_file)
        assert meta["svg_sha256"] == _sha256(svg_file)
        assert meta["synthetic"] is False


def test_round15_gen2_experiment_bundle_and_smoke_metrics():
    exp_dir = ROOT / "experiments" / "round15_gen2_multimodal_cd"
    for fname in (
        "experiment_plan.md",
        "subterra_nisar_gen2_discovery.ipynb",
        "validation_report.html",
        "smoke_test_outputs.json",
        "r14_reaches_glo30_gate2_audit.csv",
    ):
        p = exp_dir / fname
        assert p.exists() and p.stat().st_size > 500, f"Missing or tiny {p}"

    nb = json.loads((exp_dir / "subterra_nisar_gen2_discovery.ipynb").read_text(encoding="utf-8"))
    assert nb["nbformat"] == 4
    assert len(nb["cells"]) == 7

    smoke = json.loads((exp_dir / "smoke_test_outputs.json").read_text(encoding="utf-8"))
    assert smoke["success"] is True
    assert smoke["cd_ready"] is True
    assert abs(smoke["metrics"]["primary_metric"] - 0.211419) < 1e-6


def test_round15_record_manifest_memory_and_certificate():
    rec = json.loads((ROOT / "state" / "round15_gen2_record.json").read_text(encoding="utf-8"))
    assert rec["round"] == 15
    assert rec["dataset_gen2"]["zero_nan_zero_inf_verified"] is True
    assert rec["catalogs"]["round9_catalog_changed"] is False
    assert rec["catalogs"]["round9_verified_anomalies_count"] == 6
    assert rec["catalogs"]["round14_sband_reaches_glo30_gate2_loose_pass"] == 17
    assert rec["catalogs"]["round14_sband_reaches_glo30_gate2_strict_pass"] == 16
    assert rec["catalogs"]["depth_estimate_m"] is None
    assert abs(rec["gen2_experiment"]["local_validation"]["starter_baseline_score"] - 0.211419) < 1e-6
    assert rec["gen2_experiment"]["local_validation"]["trivial_constant_score"] == 0.0

    r9 = json.loads((ROOT / "catalog" / "verified_anomalies.geojson").read_text(encoding="utf-8"))
    assert len(r9["features"]) == 6

    manifest = json.loads((ROOT / "state" / "run_manifest.json").read_text(encoding="utf-8"))
    assert "round15_gen2" in manifest
    assert manifest["round15_gen2"]["round9_catalog_changed"] is False

    conn = sqlite3.connect(ROOT / "state" / "memory" / "1_episodic_runs.sqlite")
    n_audit = conn.execute("SELECT COUNT(*) FROM round15_glo30_gate2_audit").fetchone()[0]
    n_exp = conn.execute("SELECT COUNT(*) FROM round15_gen2_experiments").fetchone()[0]
    conn.close()
    assert n_audit == 18
    assert n_exp >= 1

    sem = json.loads((ROOT / "state" / "memory" / "2_semantic_knowledge.json").read_text(encoding="utf-8"))
    assert "round15_gen2_multimodal_priors" in sem

    fail = yaml.safe_load((ROOT / "state" / "memory" / "3_failure_registry.yaml").read_text(encoding="utf-8"))
    ids = {x["id"] for x in fail.get("mistakes", [])}
    assert {"R14M1", "R14M2", "R14M3", "R15M1", "R15M2"}.issubset(ids)

    evo = json.loads((ROOT / "state" / "memory" / "4_evolution_generation.json").read_text(encoding="utf-8"))
    assert evo["generation"] >= 3
    assert "round15_gen2_multimodal_cd" in evo

    cert = (ROOT / "catalog" / "AUDIT_CERTIFICATE.md").read_text(encoding="utf-8")
    assert "<!-- ROUND15:BEGIN -->" in cert
    assert "<!-- ROUND15:END -->" in cert
