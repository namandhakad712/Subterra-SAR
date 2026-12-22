"""Release v2.0.0 archival metadata, immutable Round-18 artifact SHA-256, and backward-compatibility tests."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# Mutable top-level release files updated in v3.0.0 (SHA-256 verified in release/v3.0.0/dataset_meta.yaml)
SUPERSEDED_IN_V3 = {
    "paper/main.pdf",
    "paper/main.tex",
    "paper/references.bib",
    "catalog/AUDIT_CERTIFICATE.md",
    "catalog/AGENT_MEMORY.md",
    "state/run_manifest.json",
    "state/memory/3_failure_registry.yaml",
    "state/memory/4_evolution_generation.json",
    "site/index.html",
    "site/gallery.html",
    "site/assets/data.js",
    "site/assets/app.js",
    "CITATION.cff",
    "README.md",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _live_pytest_passed() -> int:
    rep_path = ROOT / "outputs" / "pytest_report.txt"
    if rep_path.exists():
        rep = rep_path.read_text(encoding="utf-8")
        found = [int(x) for x in re.findall(r"(\d+) passed", rep)]
        assert found, "outputs/pytest_report.txt missing passed count"
        return found[-1]
    cert = (ROOT / "catalog" / "AUDIT_CERTIFICATE.md").read_text(encoding="utf-8")
    m = re.search(r"^- Tests: \*\*(\d+) passed / (\d+) collected\*\*", cert, flags=re.M)
    assert m is not None, "AUDIT_CERTIFICATE.md missing test count"
    return int(m.group(1))


def test_v2_release_directory_and_citation_cff():
    rel = ROOT / "release" / "v2.0.0"
    for name in ("dataset_meta.yaml", "DATASET_CARD.md", "RELEASE_NOTES_v2.0.0.md"):
        p = rel / name
        assert p.exists() and p.stat().st_size > 500, name
    cff = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert cff["cff-version"] == "1.2.0"
    assert cff["version"] in {"2.0.0", "3.0.0"}
    assert "Subterra-SAR" in cff["repository-code"]


def test_v2_dataset_meta_yaml_schema_and_sha256_integrity():
    meta = yaml.safe_load((ROOT / "release" / "v2.0.0" / "dataset_meta.yaml").read_text(encoding="utf-8"))
    assert meta["name"] == "SubTerra-SAR-Bench"
    assert meta["version"] == "2.0.0"
    assert meta["release_tag"] == "v2.0.0"
    assert meta["domain"] == "Earth Science"
    assert meta["licenses"] == {"dataset": "CC-BY-4.0", "code": "MIT"}
    hm = meta["headline_metrics"]
    assert hm["round18_verified_buried_paleochannels"] == 9
    assert abs(hm["round18_verified_total_length_km"] - 28.634) < 0.002
    assert hm["round18_windows_scanned"] == 9
    assert abs(hm["round18_total_area_km2"] - 22028.32) < 0.05
    assert abs(hm["round18_bare_sand_km2"] - 21065.93) < 0.05
    assert hm["gallery_proofs_total"] == 112
    assert hm["offline_tests_passed"] == 326
    assert len(meta["files"]) >= 20
    for entry in meta["files"]:
        fp = ROOT / entry["path"]
        assert fp.exists(), f"Missing inventoried v2 file: {entry['path']}"
        if entry["path"] in SUPERSEDED_IN_V3:
            assert fp.stat().st_size > 0, entry["path"]
            continue
        assert fp.stat().st_size == entry["bytes"], entry["path"]
        assert _sha256(fp) == entry["sha256"], f"SHA-256 mismatch for {entry['path']}"


def test_v2_all_docs_site_paper_and_manifest_synchronized():
    n_passed = _live_pytest_passed()
    assert n_passed >= 326
    archival = [
        ROOT / "release" / "v2.0.0" / "DATASET_CARD.md",
        ROOT / "release" / "v2.0.0" / "RELEASE_NOTES_v2.0.0.md",
    ]
    for p in archival:
        txt = p.read_text(encoding="utf-8")
        assert "__PYTEST_PASSED__" not in txt, f"Unresolved placeholder in {p}"
        assert "v2.0.0" in txt, p
        assert "326 passed" in txt, p
        assert "28.634" in txt, p
        assert "R18M2" in txt, p

    live = [
        ROOT / "README.md",
        ROOT / "site" / "index.html",
        ROOT / "site" / "assets" / "app.js",
        ROOT / "catalog" / "AUDIT_CERTIFICATE.md",
        ROOT / "catalog" / "AGENT_MEMORY.md",
        ROOT / "paper" / "main.tex",
    ]
    for p in live:
        txt = p.read_text(encoding="utf-8")
        assert "__PYTEST_PASSED__" not in txt, f"Unresolved placeholder in {p}"
        assert "v2.0.0" in txt, p
        assert f"{n_passed} passed" in txt, f"{n_passed} passed missing in {p}"
        assert "R18M2" in txt, p

    rm = json.loads((ROOT / "state" / "run_manifest.json").read_text(encoding="utf-8"))
    assert rm["release_version"] in {"2.0.0", "3.0.0"}
    assert rm["release_v2_0_0"]["tag"] == "v2.0.0"
    assert rm["release_v2_0_0"]["tests_passed"] == 326
    assert rm["release_v2_0_0"]["round18_verified_buried_count"] == 9
    assert rm["release_v2_0_0"]["gallery_proofs_total"] == 112
    assert rm["round18_thin_sand"]["bare_sand_km2"] == 21065.93
    assert rm["round18_thin_sand"]["osm_gate1_status"] == "OK_LOCAL_GEOFABRIK_PBF"

    cert = (ROOT / "catalog" / "AUDIT_CERTIFICATE.md").read_text(encoding="utf-8")
    assert "<!-- ROUND18:BEGIN -->" in cert and "<!-- ROUND18:END -->" in cert
    assert f"{n_passed} passed / {n_passed} collected" in cert


def test_v2_site_112_webp_gallery_and_8_tab_explorer():
    html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for req in (
        "catalog/round18_verified_paleochannels.geojson",
        "catalog/round18_candidates_audit.csv",
        "docs/ROUND18_SCIENTIFIC_VERDICT.md",
        "release/v2.0.0/DATASET_CARD.md",
    ):
        assert req in html, req
    data_raw = (ROOT / "site" / "assets" / "data.js").read_text(encoding="utf-8")
    for fig in (
        "round18_fig1_thin_sand_physics_regime.webp",
        "round18_fig2_verified_paleochannel_showcase.webp",
        "round18_fig3_falsification_phase_diagram.webp",
    ):
        assert fig in data_raw, fig

    data = json.loads(data_raw.split("window.SUBTERRA_DATA = ", 1)[1].rstrip(";\n "))
    assert len(data["gallery"]) >= 112
    assert len(data["round18_verified"]) == 9
    assert len(data["round18_targets"]) == 9
    assert len(data["round18_audit"]) == 26
    for item in data["gallery"]:
        t_path = ROOT / "site" / item["thumb"]
        f_path = ROOT / "site" / item["full"]
        assert t_path.exists() and t_path.stat().st_size > 1000, item["thumb"]
        assert f_path.exists() and f_path.stat().st_size > 2000, item["full"]


def test_v2_paper_pdf_and_zero_forbidden_tokens():
    tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
    pdf = ROOT / "paper" / "main.pdf"
    assert pdf.exists() and pdf.read_bytes().startswith(b"%PDF-") and pdf.stat().st_size > 500_000
    for forbidden in ("Nubra", "Shyok", "rankify-ai/subterra-sar", "live ingestion was credibly blocked"):
        assert forbidden not in tex, forbidden
    for fig in (
        "figures/round18_fig1_thin_sand_physics_regime.png",
        "figures/round18_fig2_verified_paleochannel_showcase.png",
    ):
        assert fig in tex, fig


def test_v2_repo_wide_zero_secrets_and_zero_private_emails():
    secret_re = re.compile(
        r"(eyJ[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BHOO_PASSWORD\s*=\s*(?!your_bhoonidhi_password\b|<[^>]+>|\.{3})\S+)"
    )
    private_email_re = re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|yahoo|outlook|hotmail|protonmail|icloud)\.com", re.I)
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    extra = [
        "CITATION.cff",
        "release/v2.0.0/dataset_meta.yaml",
        "release/v2.0.0/DATASET_CARD.md",
        "release/v2.0.0/RELEASE_NOTES_v2.0.0.md",
        "docs/ROUND18_SCIENTIFIC_VERDICT.md",
        "catalog/round18_verified_paleochannels.geojson",
        "catalog/round18_target_summary.csv",
        "catalog/round18_candidates_audit.csv",
        "state/round18_gate4_visual_review.jsonl",
        "state/round18_osm_gate1_pbf_results.json",
        "src/subterra_sar/discovery/multiscale_lband.py",
        "site/assets/data.js",
        "site/assets/app.js",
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
