"""Release v3.0.0 (SubTerra-SAR-Bench; EarthArXiv DOI 10.31223/X5KV6K) metadata, SHA-256, 164-proof portal, and hygiene tests."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DOI = "10.31223/X5KV6K"

# Mutable portal & top-level metadata files upgraded in v4.0.0 (verified in tests/test_v4_0_0_atlas_release.py)
SUPERSEDED_IN_V4 = {
    "CITATION.cff",
    "README.md",
    "site/index.html",
    "site/gallery.html",
    "site/assets/data.js",
    "site/assets/app.js",
    "site/assets/styles.css",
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


def test_v3_release_directory_and_citation_cff_doi():
    rel = ROOT / "release" / "v3.0.0"
    for name in ("dataset_meta.yaml", "DATASET_CARD.md", "RELEASE_NOTES_v3.0.0.md"):
        p = rel / name
        assert p.exists() and p.stat().st_size > 1000, name

    cff = yaml.safe_load((ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert cff["cff-version"] == "1.2.0"
    assert cff["version"] in {"3.0.0", "4.0.0"}
    assert cff["doi"] == DOI
    assert len(cff["authors"]) == 1
    assert cff["authors"][0]["given-names"] == "Naman"
    assert cff["authors"][0]["family-names"] == "Dhakad"
    assert cff["authors"][0]["email"] == "thisisnaman@duck.com"
    assert "0009-0006-8490-6169" in cff["authors"][0]["orcid"]
    assert cff["preferred-citation"]["doi"] == DOI


def test_v3_dataset_meta_yaml_schema_and_exact_sha256_integrity():
    meta = yaml.safe_load((ROOT / "release" / "v3.0.0" / "dataset_meta.yaml").read_text(encoding="utf-8"))
    assert meta["name"] == "SubTerra-SAR-Bench"
    assert meta["version"] == "3.0.0"
    assert meta["release_tag"] == "v3.0.0"
    assert meta["doi"] == DOI
    assert meta["domain"] == "Earth Science"
    assert meta["licenses"] == {"dataset": "CC-BY-4.0", "code": "MIT"}
    hm = meta["headline_metrics"]
    assert hm["verified_buried_paleochannels_total"] == 22
    assert abs(hm["verified_buried_total_length_km"] - 73.814) < 0.002
    assert hm["sahara_verified_count"] == 6
    assert abs(hm["sahara_verified_length_km"] - 24.935) < 0.002
    assert hm["oman_verified_count"] == 16
    assert abs(hm["oman_verified_length_km"] - 48.879) < 0.002
    assert abs(hm["oman_7tile_watershed_area_km2"] - 17133.54) < 0.05
    assert hm["unique_thin_sand_windows_r18_r20"] == 19
    assert abs(hm["total_area_km2_r18_r20"] - 46278.52) < 0.05
    assert abs(hm["bare_sand_km2_r18_r20"] - 41361.96) < 0.05
    assert hm["cross_sensor_11yr_confirmed_count"] == 22
    assert hm["gate4_chips_reviewed_r18_r20"] == 79
    assert hm["gate4_abstentions"] == 0
    assert hm["gallery_proofs_total"] == 164
    assert hm["evolution_generation"] == 6
    assert hm["offline_tests_passed"] == _live_pytest_passed()
    assert len(meta["files"]) >= 35
    for entry in meta["files"]:
        fp = ROOT / entry["path"]
        assert fp.exists(), f"Missing inventoried v3 file: {entry['path']}"
        if entry["path"] in SUPERSEDED_IN_V4:
            assert fp.stat().st_size > 0, entry["path"]
            continue
        assert fp.stat().st_size == entry["bytes"], f"Size mismatch for {entry['path']}"
        assert _sha256(fp) == entry["sha256"], f"SHA-256 mismatch for {entry['path']}"


def test_v3_all_docs_site_paper_memory_and_manifest_synchronized():
    n_passed = _live_pytest_passed()
    assert n_passed >= 350
    passed_tok = f"{n_passed} passed"
    targets = [
        ROOT / "README.md",
        ROOT / "catalog" / "AUDIT_CERTIFICATE.md",
        ROOT / "catalog" / "AGENT_MEMORY.md",
        ROOT / "paper" / "main.tex",
        ROOT / "release" / "v3.0.0" / "DATASET_CARD.md",
        ROOT / "release" / "v3.0.0" / "RELEASE_NOTES_v3.0.0.md",
    ]
    for p in targets:
        txt = p.read_text(encoding="utf-8")
        assert "__PYTEST_PASSED__" not in txt, f"Unresolved placeholder in {p}"
        assert "v3.0.0" in txt, p
        assert DOI in txt, f"DOI {DOI} missing in {p}"
        assert passed_tok in txt, f"{passed_tok} missing in {p}"
        assert "73.814" in txt, f"73.814 km missing in {p}"
        assert "R20M1" in txt and "R20M2" in txt, f"R20M1/R20M2 missing in {p}"

    rm = json.loads((ROOT / "state" / "run_manifest.json").read_text(encoding="utf-8"))
    assert rm["release_version"] == "3.0.0"
    assert rm["eartharxiv_doi"] == DOI
    r3 = rm["release_v3_0_0"]
    assert r3["tag"] == "v3.0.0"
    assert r3["tests_passed"] == n_passed
    assert r3["verified_buried_count"] == 22
    assert abs(r3["verified_buried_length_km"] - 73.814) < 0.002
    assert r3["gallery_proofs_total"] == 164
    assert r3["evolution_generation"] == 6

    reg = yaml.safe_load((ROOT / "state" / "memory" / "3_failure_registry.yaml").read_text(encoding="utf-8"))
    assert len(reg["invariants_non_negotiable"]) == 4
    mistake_ids = {m["id"] for m in reg["mistakes"]}
    assert {"R18M1", "R18M2", "R20M1", "R20M2"}.issubset(mistake_ids)

    evo = json.loads((ROOT / "state" / "memory" / "4_evolution_generation.json").read_text(encoding="utf-8"))
    assert evo["generation"] == 6
    assert evo["round20_breakthroughs"]["cumulative_verified_reaches"] == 22

    cert = (ROOT / "catalog" / "AUDIT_CERTIFICATE.md").read_text(encoding="utf-8")
    assert "<!-- ROUND19_20:BEGIN -->" in cert and "<!-- ROUND19_20:END -->" in cert
    assert f"{n_passed} passed / {n_passed} collected" in cert


def test_v3_site_164_webp_gallery_and_11_tab_explorer():
    html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    for req in (
        DOI,
        "73.814",
        "catalog/round20_oman_nejd_watershed.geojson",
        "catalog/round20_selima_s5_nasv_verified.geojson",
        "release/v3.0.0/DATASET_CARD.md",
    ):
        assert req in html, f"Missing token in site/index.html: {req}"

    gallery_html = (ROOT / "site" / "gallery.html").read_text(encoding="utf-8")
    assert DOI in gallery_html

    data_raw = (ROOT / "site" / "assets" / "data.js").read_text(encoding="utf-8")
    data = json.loads(data_raw.split("window.SUBTERRA_DATA = ", 1)[1].rstrip(";\n "))
    assert len(data["gallery"]) >= 164
    assert len(data["v3_verified_22"]) == 22
    assert abs(sum(r["length_km"] for r in data["v3_verified_22"]) - 73.814) < 0.002
    assert len(data["r20_nesz_benchmark"]) == 11
    assert len(data["r20_cyclone_timeseries"]) == 8
    assert all(r["selima_interfl_hh_db"] is not None for r in data["r20_cyclone_timeseries"])
    for fig in (
        "round20_fig1_nasv_vs_2005_nesz_unlock.webp",
        "round20_fig2_oman_east_extension_mosaic.webp",
        "round20_fig3_cyclone_mekunu_hydro_radar_transient.webp",
        "round19_fig1_alos_vs_nisar_11yr_stability.webp",
        "round19_fig2_oman_nejd_buried_watershed_mosaic.webp",
        "round19_fig3_selima_benchmark_and_extension.webp",
    ):
        assert fig in data_raw, fig

    thumbs = sorted((ROOT / "site" / "assets" / "gallery" / "thumbs").glob("*.webp"))
    fulls = sorted((ROOT / "site" / "assets" / "gallery" / "full").glob("*.webp"))
    assert len(thumbs) >= 164 and len(thumbs) == len(fulls)
    for item in data["gallery"]:
        t_path = ROOT / "site" / item["thumb"]
        f_path = ROOT / "site" / item["full"]
        assert t_path.exists() and t_path.stat().st_size > 1000, item["thumb"]
        assert f_path.exists() and f_path.stat().st_size > 2000, item["full"]


def test_v3_paper_pdf_eartharxiv_compliance_and_zero_leaked_tokens():
    tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
    pdf = ROOT / "paper" / "main.pdf"
    assert pdf.exists() and pdf.read_bytes().startswith(b"%PDF-")
    assert 500_000 < pdf.stat().st_size < 40 * 1024 * 1024
    for req in (
        "Naman Dhakad",
        "0009-0006-8490-6169",
        DOI,
        "EarthArXiv",
        "figures/round20_fig1_nasv_vs_2005_nesz_unlock.png",
        "figures/round20_fig2_oman_east_extension_mosaic.png",
        "figures/round20_fig3_cyclone_mekunu_hydro_radar_transient.png",
    ):
        assert req in tex, f"Missing in paper/main.tex: {req}"
    for forbidden in ("cite: ks_", "ks_", "Nubra", "Shyok", "rankify-ai/subterra-sar"):
        assert forbidden not in tex, f"Forbidden token in paper/main.tex: {forbidden}"


def test_v3_oman_geojson_and_verdict_doc_2dp_reconciliation():
    gj = json.loads((ROOT / "catalog" / "round20_oman_nejd_watershed.geojson").read_text(encoding="utf-8"))
    verdict = (ROOT / "docs" / "ROUND20_SCIENTIFIC_VERDICT.md").read_text(encoding="utf-8")
    tex = (ROOT / "paper" / "main.tex").read_text(encoding="utf-8")
    tiles = {
        f["properties"]["target_id"]: f["properties"]
        for f in gj["features"]
        if f["properties"].get("feature_type") == "SURVEY_TILE_FOOTPRINT"
    }
    assert len(tiles) == 7
    assert "0.44" in tex and "60.12" in tex
    assert "0.44" in verdict and "60.12" in verdict
    assert "N19E054" in verdict and "Table 4C" in verdict


def test_v3_repo_wide_zero_secrets_zero_ks_tokens_and_zero_private_emails():
    secret_re = re.compile(
        r"(eyJ[A-Za-z0-9_-]{40,}\.[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BHOO_PASSWORD\s*=\s*(?!your_bhoonidhi_password\b|<[^>]+>|\.{3})\S+)"
    )
    private_email_re = re.compile(r"[A-Za-z0-9._%+-]+@(?:gmail|yahoo|outlook|hotmail|protonmail|icloud)\.com", re.I)
    ks_re = re.compile(r"\[cite:\s*ks_[A-Za-z0-9_-]+\]")
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    extra = [
        "CITATION.cff",
        "README.md",
        "paper/main.tex",
        "paper/references.bib",
        "docs/ROUND20_SCIENTIFIC_VERDICT.md",
        "release/v3.0.0/dataset_meta.yaml",
        "release/v3.0.0/DATASET_CARD.md",
        "release/v3.0.0/RELEASE_NOTES_v3.0.0.md",
        "site/index.html",
        "site/gallery.html",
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
        if rel not in {"tests/test_v3_0_0_release_sync.py", "tests/test_round19_watershed_and_crosssensor.py"}:
            assert ks_re.search(txt) is None, f"Leaked cite:ks_ token in {rel}"
