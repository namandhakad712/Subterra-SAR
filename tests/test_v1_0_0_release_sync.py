"""Release v1.0.0 archival metadata, immutable artifact SHA-256, and backward-compatibility tests."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# Mutable top-level release files updated in v2.0.0 (SHA-256 verified in release/v2.0.0/dataset_meta.yaml)
SUPERSEDED_IN_V2 = {
    "paper/main.pdf",
    "paper/main.tex",
    "paper/references.bib",
    "catalog/verified_anomalies.geojson",
    "catalog/AUDIT_CERTIFICATE.md",
    "catalog/AGENT_MEMORY.md",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_v1_release_directory_and_files_present():
    rel = ROOT / "release" / "v1.0.0"
    for name in ("dataset_meta.yaml", "DATASET_CARD.md", "RELEASE_NOTES_v1.0.0.md"):
        p = rel / name
        assert p.exists() and p.stat().st_size > 500, name
    cff_path = ROOT / "CITATION.cff"
    assert cff_path.exists() and cff_path.stat().st_size > 400
    cff = yaml.safe_load(cff_path.read_text(encoding="utf-8"))
    assert cff["cff-version"] == "1.2.0"
    assert cff["version"] in {"1.0.0", "2.0.0", "3.0.0"}
    assert "Subterra-SAR" in cff["repository-code"]
    r16_chips = sorted((ROOT / "outputs" / "chips" / "round16_r01_r18").glob("R*_gate4_6panel.png"))
    assert len(r16_chips) == 18, f"Expected 18 Round 16 Gate 4 chips, got {len(r16_chips)}"


def test_v1_dataset_meta_yaml_schema_and_sha256_integrity():
    meta = yaml.safe_load((ROOT / "release" / "v1.0.0" / "dataset_meta.yaml").read_text(encoding="utf-8"))
    assert meta["name"] == "SubTerra-SAR-Bench"
    assert meta["version"] == "1.0.0"
    assert meta["release_tag"] == "v1.0.0"
    assert meta["domain"] == "Earth Science"
    assert meta["licenses"] == {"dataset": "CC-BY-4.0", "code": "MIT"}
    assert meta["headline_metrics"]["verified_live_catalog_features"] == 6
    assert meta["headline_metrics"]["offline_tests_passed"] == 310
    assert len(meta["files"]) >= 15
    for entry in meta["files"]:
        fp = ROOT / entry["path"]
        assert fp.exists(), f"Missing inventoried file: {entry['path']}"
        if entry["path"] in SUPERSEDED_IN_V2:
            assert fp.stat().st_size > 0, entry["path"]
            continue
        assert fp.stat().st_size == entry["bytes"], entry["path"]
        assert _sha256(fp) == entry["sha256"], f"SHA-256 mismatch for {entry['path']}"


def test_v1_dataset_card_covers_all_four_benchmarks():
    card = (ROOT / "release" / "v1.0.0" / "DATASET_CARD.md").read_text(encoding="utf-8")
    for token in ("Wadi Howar", "C049", "C596", "R01", "R18", "WT1_shahgarh_core", "349.20", "R15M3", "R16M1", "R17M1", "R17M2"):
        assert token in card, token


def test_v1_release_notes_complete():
    notes = (ROOT / "release" / "v1.0.0" / "RELEASE_NOTES_v1.0.0.md").read_text(encoding="utf-8")
    for token in ("v1.0.0", "310 passed", "EarthArXiv", "6 Round-9 features", "0.12–0.45 km", "R15M3", "R17M2"):
        assert token in notes, token


def test_v1_handoff_round18_bootstrap_complete():
    h18 = (ROOT / "HANDOFF_ROUND18_NEW_SESSION.md").read_text(encoding="utf-8")
    for token in (
        "v1.0.0",
        "R15M3",
        "R16M1",
        "R17M1",
        "R17M2",
        "SUBTERRA_EDL_TOKEN",
        "BHOO_USERNAME",
        "BHOO_PASSWORD",
        "Selima",
        "Rub' al Khali",
        "Kufrah",
        "310 passed",
    ):
        assert token in h18, token


def test_v1_all_docs_and_site_headline_numbers_synchronized():
    archival = [
        ROOT / "HANDOFF_ROUND18_NEW_SESSION.md",
        ROOT / "release" / "v1.0.0" / "RELEASE_NOTES_v1.0.0.md",
    ]
    for p in archival:
        txt = p.read_text(encoding="utf-8")
        assert "v1.0.0" in txt, p
        assert "310 passed" in txt, p
        assert "349.20" in txt, p
        assert "219" in txt, p

    live = [
        ROOT / "README.md",
        ROOT / "site" / "index.html",
        ROOT / "catalog" / "AUDIT_CERTIFICATE.md",
        ROOT / "catalog" / "AGENT_MEMORY.md",
        ROOT / "paper" / "main.tex",
    ]
    for p in live:
        txt = p.read_text(encoding="utf-8")
        assert "v1.0.0" in txt, p
        assert "349.20" in txt, p
        assert "219" in txt, p
        m = re.search(r"(\d+) passed", txt)
        assert m is not None and int(m.group(1)) >= 310, p

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for token in ("CITATION.cff", "gallery.html", "10.1126/science.218.4576.1004"):
        assert token in readme, f"README missing citation/gallery token: {token}"


def test_v1_site_html_zero_stale_banners_and_key_links():
    html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for required in (
        "round17_fig1_western_thar_dualband_ls_qpdh_plate.png",
        "paper/main.pdf",
        "catalog/AUDIT_CERTIFICATE.md",
        "catalog/round17_r01_r09_live_dualband_audit.csv",
        "catalog/round17_western_thar_dualband_candidates.csv",
        "release/v1.0.0/DATASET_CARD.md",
        "HANDOFF_ROUND18_NEW_SESSION.md",
        "gallery.html",
        "gsap.min.js",
        "ScrollTrigger.min.js",
        "assets/data.js",
        "assets/app.js",
        "assets/styles.css",
    ):
        assert required in html, required
    for stale in (
        "round 15 / gen-2 · 16/18 strict GLO-30 Gate 2 corroborated",
        "283 passed",
        "279 passed",
        "300 passed",
        "24h multi-modal CD launching",
    ):
        assert stale not in html, stale

    gallery_html = (ROOT / "site" / "gallery.html").read_text(encoding="utf-8")
    for token in ("assets/data.js", "assets/app.js", "assets/styles.css", "gsap.min.js"):
        assert token in gallery_html, token
    data_raw = (ROOT / "site" / "assets" / "data.js").read_text(encoding="utf-8")
    json_str = data_raw.split("window.SUBTERRA_DATA = ", 1)[1].rstrip(";\n ")
    data = json.loads(json_str)
    assert len(data["gallery"]) >= 75
    assert len(data["verified_catalog"]) == 6
    assert len(data["round16_audit"]) == 18
    assert len(data["round17_r01_r09"]) == 9
    assert len(data["round17_gate4"]) == 8
    for item in data["gallery"]:
        t_path = ROOT / "site" / item["thumb"]
        f_path = ROOT / "site" / item["full"]
        assert t_path.exists() and t_path.stat().st_size > 1000, f"Missing/empty thumb: {item['thumb']}"
        assert f_path.exists() and f_path.stat().st_size > 2000, f"Missing/empty full webp: {item['full']}"


def test_v1_agent_memory_reconciled_to_round17_v1():
    am = (ROOT / "catalog" / "AGENT_MEMORY.md").read_text(encoding="utf-8")
    head = am[:4500]
    assert "v1.0.0" in head or "v2.0.0" in head or "v3.0.0" in head
    m = re.search(r"(\d+) passed", head)
    assert m is not None and int(m.group(1)) >= 310
    assert "5 LIVE VERIFIED CATALOG" not in head
    assert "122/122" not in head


def test_v1_run_manifest_v1_release_block():
    rm = json.loads((ROOT / "state" / "run_manifest.json").read_text(encoding="utf-8"))
    assert rm["release_version"] in {"1.0.0", "2.0.0", "3.0.0"}
    rel = rm["release_v1_0_0"]
    assert rel["tag"] == "v1.0.0"
    assert rel["tests_passed"] == 310
    assert rel["tests_skipped_local_osm"] == 4
    assert rel["verified_catalog_count"] == 6
    assert rel["western_thar_hyperarid_dry_sand_km2"] == 349.20


def test_v1_repo_wide_zero_secrets_and_zero_private_emails():
    secret_re = re.compile(
        r"(eyJ[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BHOO_PASSWORD\s*=\s*(?!your_bhoonidhi_password\b|<[^>]+>|\.{3})\S+)"
    )
    private_email_re = re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|yahoo|outlook|hotmail|protonmail|icloud)\.com", re.I)
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    extra = [
        "CITATION.cff",
        "site/gallery.html",
        "site/assets/styles.css",
        "site/assets/app.js",
        "site/assets/data.js",
        "release/v1.0.0/dataset_meta.yaml",
        "release/v1.0.0/DATASET_CARD.md",
        "release/v1.0.0/RELEASE_NOTES_v1.0.0.md",
        "HANDOFF_ROUND18_NEW_SESSION.md",
    ]
    checked = set(tracked) | set(extra)
    skip_ext = {".png", ".svg", ".pdf", ".sqlite", ".npz", ".tif", ".tiff", ".h5", ".jpg", ".jpeg", ".webp"}
    for rel in sorted(checked):
        p = ROOT / rel
        if not p.exists() or p.suffix.lower() in skip_ext:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        assert secret_re.search(txt) is None, f"Secret leak in {rel}"
        assert private_email_re.search(txt) is None, f"Private email in {rel}"
