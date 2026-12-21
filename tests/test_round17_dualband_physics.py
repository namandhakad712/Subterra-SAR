"""Round-17 live dual-band L-S & full quad-pol QPDH pure-physics audit, manuscript, and audit-parity tests."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_round17_multi_archive_census_recorded():
    rec = json.loads((ROOT / "state" / "round17_dualband_record.json").read_text(encoding="utf-8"))
    census = rec["multi_archive_census"]
    assert census["western_thar_sand_sea"]["nasa_lband_total"] == 26
    assert census["western_thar_sand_sea"]["nasa_lband_modes"]["QPDH"] == 6
    assert census["western_thar_sand_sea"]["bhoonidhi_sband_online"] == 219
    assert census["western_thar_sand_sea"]["simultaneous_dualband_available"] is True
    assert census["rub_al_khali"]["nasa_lband_total"] == 183
    assert census["rub_al_khali"]["bhoonidhi_sband_online"] == 0
    assert census["rub_al_khali"]["simultaneous_dualband_available"] is False
    assert census["sahara_wadi_howar"]["nasa_lband_total"] == 66
    assert census["sahara_wadi_howar"]["bhoonidhi_sband_online"] == 0
    assert census["sahara_wadi_howar"]["simultaneous_dualband_available"] is False


def test_round17_r01_r09_live_dualband_audit_csv_and_manifest():
    csv_p = ROOT / "catalog" / "round17_r01_r09_live_dualband_audit.csv"
    man_p = ROOT / "catalog" / "round17_r01_r09_live_dualband_audit.csv.manifest.json"
    assert csv_p.exists() and man_p.exists()
    man = json.loads(man_p.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(csv_p)
    assert man["synthetic"] is False
    assert man["n_rows"] == 9
    assert man["n_in_band_3p5_9p5"] == 0
    rows = list(csv.DictReader(csv_p.open(encoding="utf-8")))
    assert [r["reach_id"] for r in rows] == [f"R{i:02d}" for i in range(1, 10)]
    for r in rows:
        assert float(r["median_abs_ls_db"]) < 3.5
        assert float(r["in_band_3p5_9p5_frac"]) <= 0.03
        assert r["depth_interp"] == "DIFFERENTIAL_OUTSIDE_PENETRATION_BAND"


def test_round17_r06_r07_r09_qpdh_dihedral_double_bounce():
    csv_p = ROOT / "catalog" / "round17_r01_r09_live_dualband_audit.csv"
    by_id = {r["reach_id"]: r for r in csv.DictReader(csv_p.open(encoding="utf-8"))}
    for rid in ("R06", "R07", "R09"):
        assert float(by_id[rid]["qpdh_alpha_deg_med"]) >= 74.0
        assert float(by_id[rid]["qpdh_H_med"]) <= 0.60


def test_round17_western_thar_candidates_csv_and_manifest():
    csv_p = ROOT / "catalog" / "round17_western_thar_dualband_candidates.csv"
    man_p = ROOT / "catalog" / "round17_western_thar_dualband_candidates.csv.manifest.json"
    assert csv_p.exists() and man_p.exists()
    man = json.loads(man_p.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(csv_p)
    assert man["synthetic"] is False
    assert man["n_rows"] == 18
    assert man["n_pre_gate4_survivors"] == 0
    assert man["n_gate4_survivors"] == 0
    assert man["n_promoted_to_verified_catalog"] == 0
    rows = list(csv.DictReader(csv_p.open(encoding="utf-8")))
    assert len(rows) == 18
    assert all(r["zone"] == "WT1_shahgarh_core" for r in rows)
    assert all(r["pre_gate4_pass_all"] == "False" for r in rows)
    assert all(float(r["median_abs_delta_ls_db"]) < 3.5 for r in rows)


def test_round17_scale_independent_connected_component_ceiling():
    rec = json.loads((ROOT / "state" / "round17_dualband_record.json").read_text(encoding="utf-8"))
    cc = rec["connected_component_diagnostics"]
    assert set(cc.keys()) == {"WT1_shahgarh_core", "WT2_shahgarh_ghotaru", "WT3_sam_dhanana"}
    for zone, stats in cc.items():
        for key in ("desc_abs_ge_3p5", "asc_abs_ge_3p5", "joint_abs_ge_3p0"):
            assert stats[key]["max_bbox_km"] < 0.50, (zone, key, stats[key]["max_bbox_km"])


def test_round17_dry_sand_centering_and_zero_slope_bias():
    rec = json.loads((ROOT / "state" / "round17_dualband_record.json").read_text(encoding="utf-8"))
    zs = rec["western_thar_zone_summaries"]
    total_hyperarid = sum(v["hyperarid_km2"] for v in zs.values())
    assert abs(total_hyperarid - 349.20) < 0.05
    for zone, v in zs.items():
        assert v["desc_stats"]["delta_p05_med_p95"][1] == 0.0
        assert v["asc_stats"]["delta_p05_med_p95"][1] == 0.0
        assert abs(v["abs_delta_vs_slope_r"]) < 0.05, (zone, v["abs_delta_vs_slope_r"])
        assert v["mining_stats"]["DESC_164_QPDH_CRNA"]["mined_ge_1p5km"] == 0
        assert v["mining_stats"]["ASC_041_DHDH_DHNA"]["mined_ge_1p5km"] == 0


def test_round17_gate4_visual_review_zero_abstentions():
    jsonl_p = ROOT / "state" / "round17_gate4_visual_review.jsonl"
    assert jsonl_p.exists()
    records = [json.loads(l) for l in jsonl_p.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(records) == 8
    for r in records:
        assert r["round"] == 17
        assert r["gate4_verdict"] == "REJECT"
        assert r["has_live_lband_panel"] is True
        assert r["has_live_delta_ls_panel"] is True
        assert r["optically_invisible"] is False
        assert len(r["notes"]) >= 40
        chip = ROOT / r["chip_path"]
        assert chip.exists() and chip.stat().st_size > 50_000


def test_round17_summary_plate_and_manifest():
    png = ROOT / "outputs" / "figures" / "round17_fig1_western_thar_dualband_ls_qpdh_plate.png"
    svg = ROOT / "outputs" / "figures" / "round17_fig1_western_thar_dualband_ls_qpdh_plate.svg"
    man_p = ROOT / "outputs" / "figures" / "round17_fig1_western_thar_dualband_ls_qpdh_plate.png.manifest.json"
    assert png.exists() and png.stat().st_size > 100_000
    assert svg.exists() and svg.stat().st_size > 100_000
    man = json.loads(man_p.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(png)
    assert man["svg_sha256"] == _sha256(svg)
    assert man["synthetic"] is False


def test_round17_zero_ml_and_modality_firewall_invariants():
    rec = json.loads((ROOT / "state" / "round17_dualband_record.json").read_text(encoding="utf-8"))
    assert "ZERO ML" in rec["methodology"]
    assert "ZERO DEM" in rec["methodology"] and "R15M3" in rec["methodology"]
    reg = yaml.safe_load((ROOT / "state" / "memory" / "3_failure_registry.yaml").read_text(encoding="utf-8"))
    ids = {m["id"] for m in reg["mistakes"]}
    assert {"R15M3", "R16M1", "R17M1", "R17M2"} <= ids
    va = json.loads((ROOT / "catalog" / "verified_anomalies.geojson").read_text(encoding="utf-8"))
    assert len(va["features"]) == 6
    assert all(f["properties"].get("depth_estimate_m") is None for f in va["features"])


def test_round17_audit_certificate_clean_section5_and_block():
    cert = (ROOT / "catalog" / "AUDIT_CERTIFICATE.md").read_text(encoding="utf-8")
    assert "ISRO Bhoonidhi S-band access not configured" not in cert
    assert "Sentinel-2 NDVI (Gate 3) requires CDSE OAuth" not in cert
    assert "No VLM API key configured" not in cert
    assert "<!-- ROUND17:BEGIN -->" in cert
    assert "<!-- ROUND17:END -->" in cert
    m = re.search(r"(\d+) passed / (\d+) collected", cert)
    assert m is not None and int(m.group(1)) == int(m.group(2)) >= 310


def test_round17_manuscript_and_pdf_clean():
    tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
    bib = (ROOT / "paper" / "references.bib").read_text(encoding="utf-8")
    pdf = ROOT / "paper" / "main.pdf"
    assert pdf.exists() and pdf.read_bytes().startswith(b"%PDF-") and pdf.stat().st_size > 100_000
    assert "https://github.com/namandhakad712/Subterra-SAR" in tex
    assert "rankify-ai/subterra-sar" not in tex
    assert "Nubra" not in tex and "Shyok" not in tex
    assert "live ingestion was credibly blocked" not in tex
    m = re.search(r"(\d+) passed / 4 local-OSM skipped", tex)
    assert m is not None and int(m.group(1)) >= 310
    assert "10.1109/TGRS.1986.289677" in bib and "10.1109/36.551935" in bib


def test_round17_docs_and_site_test_count_parity():
    assert "310 passed" in (ROOT / "HANDOFF_ROUND17.md").read_text(encoding="utf-8")
    for rel in ("README.md", "site/index.html", "HANDOFF_ROUND17.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        m = re.search(r"(\d+) passed", text)
        assert m is not None and int(m.group(1)) >= 310, rel
        assert "Round 17" in text or "ROUND 17" in text, rel


def test_round17_no_leaked_secrets_in_round17_artifacts():
    secret_re = re.compile(r"(eyJ[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BHOO_PASSWORD\s*=\s*\S+)")
    paths = [
        ROOT / "catalog" / "AUDIT_CERTIFICATE.md",
        ROOT / "README.md",
        ROOT / "site" / "index.html",
        ROOT / "HANDOFF_ROUND17.md",
        ROOT / "paper" / "main.tex",
        ROOT / "state" / "round17_dualband_record.json",
        ROOT / "state" / "round17_gate4_visual_review.jsonl",
        ROOT / "state" / "run_manifest.json",
    ]
    for p in paths:
        m = secret_re.search(p.read_text(encoding="utf-8", errors="ignore"))
        assert m is None, f"Potential secret leak in {p}"
