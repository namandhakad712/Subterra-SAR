"""Round 19b verification test suite: 11-year multi-mission PALSAR-2/NISAR cross-validation,
cross-CSV & GeoJSON exact numerical equality, S5 NESZ noise-floor compression regression,
GUNW valid fraction logging, novelty audit, Oman Nejd 5-tile watershed mosaic, 100% Gate 4
visual inspection, zero internal cite-tag leakage, SHA-256 provenance manifests, and zero-secret hygiene.
"""
import hashlib
import json
import math
import re
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent

ROUND19_MANIFEST_ARTIFACTS = [
    "catalog/round19_alos_nisar_11yr_validation.csv",
    "catalog/round19_novelty_audit.csv",
    "catalog/round19_oman_nejd_watershed.geojson",
    "catalog/round19_target_summary.csv",
    "catalog/round19_candidates_audit.csv",
    "state/round19_gate4_visual_review.jsonl",
    "docs/ROUND19_SCIENTIFIC_VERDICT.md",
    "outputs/figures/round19_fig1_alos_vs_nisar_11yr_stability.png",
    "outputs/figures/round19_fig1_alos_vs_nisar_11yr_stability.svg",
    "outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.png",
    "outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.svg",
    "outputs/figures/round19_fig3_selima_benchmark_and_extension.png",
    "outputs/figures/round19_fig3_selima_benchmark_and_extension.svg",
]

LEGACY_REMOVED_ARTIFACTS = [
    "catalog/round19_alos_nisar_multidecade_validation.csv",
    "catalog/round19_alos_nisar_multidecade_validation.csv.manifest.json",
    "outputs/figures/round19_fig1_alos_vs_nisar_20yr_stability.png",
    "outputs/figures/round19_fig1_alos_vs_nisar_20yr_stability.svg",
    "outputs/figures/round19_fig1_alos_vs_nisar_20yr_stability.png.manifest.json",
    "outputs/figures/round19_fig1_alos_vs_nisar_20yr_stability.svg.manifest.json",
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.mark.parametrize("rel_path", ROUND19_MANIFEST_ARTIFACTS)
def test_round19_artifacts_and_manifests_verified(rel_path: str):
    p = REPO / rel_path
    mp = REPO / f"{rel_path}.manifest.json"
    assert p.exists() and p.stat().st_size > 0, f"Missing or empty artifact: {rel_path}"
    assert mp.exists(), f"Missing manifest sidecar: {mp}"
    meta = json.loads(mp.read_text(encoding="utf-8"))
    assert meta["sha256"] == _sha256(p), f"SHA-256 mismatch for {rel_path}"


def test_round19_legacy_20yr_multidecade_files_removed():
    for rel in LEGACY_REMOVED_ARTIFACTS:
        assert not (REPO / rel).exists(), f"Legacy misnamed artifact still present: {rel}"


def test_round19_cross_mission_validation_all_10_reaches():
    df = pd.read_csv(REPO / "catalog/round19_alos_nisar_11yr_validation.csv")
    assert len(df) == 10
    assert (df["round_origin"] == "R18").sum() == 9
    assert (df["round_origin"] == "R19").sum() == 1
    assert (pd.to_numeric(df["baseline_years"], errors="raise") == 11.0).all()
    assert (df["same_dark_polarity"] == True).all()  # noqa: E712
    assert (df["r_palsarmed_nisar2026"] >= 0.90).all()
    assert (df["r_palsarmed_nisar2026_nonzero_only"] >= 0.90).all()
    assert (df["r_palsar2015_nisar2026"] >= 0.90).all()
    assert (df["cross_sensor_verdict"] == "CONFIRMED_11YR_STABLE_PALSAR2_NISAR").all()
    assert math.isclose(df["length_km"].sum(), 31.898, abs_tol=0.01)


def test_round19_exact_cross_csv_and_geojson_equality():
    """Verify exact numerical reconciliation across all 4 Round-19 catalogs + Round-18 audit."""
    df_11 = pd.read_csv(REPO / "catalog/round19_alos_nisar_11yr_validation.csv")
    df_c19 = pd.read_csv(REPO / "catalog/round19_candidates_audit.csv")
    df_c18 = pd.read_csv(REPO / "catalog/round18_candidates_audit.csv")
    df_nov = pd.read_csv(REPO / "catalog/round19_novelty_audit.csv")
    gj = json.loads((REPO / "catalog/round19_oman_nejd_watershed.geojson").read_text(encoding="utf-8"))
    gj_map = {
        f["properties"]["candidate_id"]: f["properties"]
        for f in gj["features"]
        if f["properties"].get("feature_type") == "VERIFIED_BURIED_PALEOCHANNEL"
    }
    r18_map = {
        r["candidate_id"]: r
        for _, r in df_c18[df_c18["gate4_verdict"] == "VERIFIED_BURIED_PALEOCHANNEL"].iterrows()
    }

    for _, r in df_11.iterrows():
        cid = r["candidate_id"]
        rn = df_nov[df_nov["candidate_id"] == cid].iloc[0]
        assert math.isclose(r["nisar_2026_c_joint_db"], rn["nisar_2026_c_joint_db"], abs_tol=1e-6), f"11yr/nov nisar mismatch on {cid}"
        assert math.isclose(r["r_palsarmed_nisar2026"], rn["r_palsarmed_nisar2026"], abs_tol=1e-6), f"11yr/nov r mismatch on {cid}"
        if cid in r18_map:
            r18 = r18_map[cid]
            assert math.isclose(r["nisar_2026_c_joint_db"], -abs(float(r18["joint_abs_dB"])), abs_tol=1e-6), f"11yr/r18 nisar mismatch on {cid}"
            assert math.isclose(r["nisar_2026_prom_1km_db"], float(r18["prom_1km_dB"]), abs_tol=1e-6), f"11yr/r18 prom mismatch on {cid}"
        if cid in gj_map:
            gp = gj_map[cid]
            assert math.isclose(r["nisar_2026_c_joint_db"], gp["nisar_2026_c_joint_db"], abs_tol=1e-6)
            assert math.isclose(r["nisar_2026_prom_1km_db"], gp["nisar_2026_prom_1km_db"], abs_tol=1e-6)
            assert math.isclose(r["palsar2_med_c_10km_db"], gp["palsar2_med_c_10km_db"], abs_tol=1e-6)
            assert math.isclose(r["palsar2_med_prom_1km_db"], gp["palsar2_med_prom_1km_db"], abs_tol=1e-6)
            assert math.isclose(r["r_palsarmed_nisar2026"], gp["r_palsarmed_nisar2026"], abs_tol=1e-6)

    # Exact A3E-C1275 match across candidates_audit and 11yr_validation
    r_c19 = df_c19[df_c19["candidate_id"] == "A3E_Shisr_East-MS-DARK-C1275"].iloc[0]
    r_11 = df_11[df_11["candidate_id"] == "A3E_Shisr_East-MS-DARK-C1275"].iloc[0]
    assert math.isclose(-abs(float(r_c19["joint_abs_dB"])), float(r_11["nisar_2026_c_joint_db"]), abs_tol=1e-6)
    assert math.isclose(float(r_c19["prom_1km_dB"]), float(r_11["nisar_2026_prom_1km_db"]), abs_tol=1e-6)
    assert math.isclose(float(r_c19["palsar2_med_c10km_db"]), float(r_11["palsar2_med_c_10km_db"]), abs_tol=1e-6)
    assert math.isclose(float(r_c19["palsar2_med_prom_1km_db"]), float(r_11["palsar2_med_prom_1km_db"]), abs_tol=1e-6)
    assert math.isclose(float(r_c19["r_palsarmed_nisar2026"]), float(r_11["r_palsarmed_nisar2026"]), abs_tol=1e-6)
    assert math.isclose(float(r_c19["r_palsar2015_nisar2026"]), float(r_11["r_palsar2015_nisar2026"]), abs_tol=1e-6)


def test_round19_novelty_audit_zero_overclaiming():
    df = pd.read_csv(REPO / "catalog/round19_novelty_audit.csv")
    assert len(df) == 10
    allowed = {
        "INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM",
        "NEWLY_MAPPED_NISAR_EXTENSION",
    }
    assert set(df["novelty_classification"]).issubset(allowed)
    s2 = df[df["candidate_id"] == "S2_Selima_CentralSheet-MS-DARK-C863"].iloc[0]
    assert s2["novelty_classification"] == "INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM"
    assert s2["glo30_d8_overlap_300m"] >= 0.25
    oman = df[df["target_id"].str.startswith("A3")]
    assert len(oman) == 9
    assert (oman["novelty_classification"] == "NEWLY_MAPPED_NISAR_EXTENSION").all()
    assert (oman["glo30_d8_overlap_300m"] == 0.0).all()
    assert (oman["glo30_d8_nearest_stream_m"] > 1000.0).all()
    joined_refs = " ".join(df["prior_literature_references"].astype(str))
    for bad in ("Ghouili", "Yang", "Ben-Romdhane"):
        assert bad not in joined_refs, f"Removed reference still in novelty CSV: {bad}"


def test_round19_oman_watershed_geojson_invariants():
    gj = json.loads((REPO / "catalog/round19_oman_nejd_watershed.geojson").read_text(encoding="utf-8"))
    assert gj["type"] == "FeatureCollection"
    feats = gj["features"]
    assert len(feats) == 17
    reaches = [f for f in feats if f["properties"]["feature_type"] == "VERIFIED_BURIED_PALEOCHANNEL"]
    conns = [f for f in feats if f["properties"]["feature_type"] == "INFERRED_GLO30_MACRO_HYDRAULIC_CONNECTOR"]
    tiles = [f for f in feats if f["properties"]["feature_type"] == "SURVEY_TILE_FOOTPRINT"]
    assert len(reaches) == 9
    assert len(conns) == 3
    assert len(tiles) == 5
    tot_len = sum(f["properties"]["length_km"] for f in reaches)
    assert math.isclose(tot_len, 28.634, abs_tol=0.01)
    assert math.isclose(gj["metadata"]["total_verified_length_km"], 28.634, abs_tol=0.01)
    for rf in reaches:
        assert rf["properties"]["depth_estimate_m"] is None
    assert "evaluator" in gj["metadata"]["r15m3_dem_policy"].lower()


def test_round19_target_summary_s5_nesz_and_gunw_coverage():
    df_t = pd.read_csv(REPO / "catalog/round19_target_summary.csv")
    df_c = pd.read_csv(REPO / "catalog/round19_candidates_audit.csv")
    assert len(df_t) == 7
    assert (df_t["g4_abstained"] == 0).all()
    assert (df_t["osm_r11m4_enclosed"] == True).all()  # noqa: E712
    assert int(df_t["g4_reviewed"].sum()) == 8
    assert int(df_t["g4_verified"].sum()) == 1
    assert int(df_t["g4_rejected"].sum()) == 7
    assert len(df_c) == 45
    assert df_c["depth_estimate_m"].isna().all()
    assert (df_c["gate4_verdict"] == "VERIFIED_BURIED_PALEOCHANNEL").sum() == 1
    assert (df_c["gate4_verdict"] == "NOT_SENT_TO_GATE4_FAILED_PRE_G4").sum() == 37

    # GUNW valid fraction logged for all 7 tiles
    for col in ("gunw_valid_fraction_desc", "gunw_valid_fraction_asc", "gunw_valid_fraction_any"):
        assert col in df_t.columns, f"Missing {col}"
        vals = pd.to_numeric(df_t[col], errors="raise")
        assert ((vals >= 0.0) & (vals <= 1.0)).all()
    dual_tiles = df_t[df_t["target_id"] != "S5_SelimaNorth_Paillou2017"]
    assert (dual_tiles["gunw_valid_fraction_desc"] >= 0.95).all()
    assert (dual_tiles["gunw_valid_fraction_asc"] >= 0.95).all()

    # S5 NESZ thermal noise-floor compression regression slope < 0.75 recorded
    s5 = df_t[df_t["target_id"] == "S5_SelimaNorth_Paillou2017"].iloc[0]
    assert float(s5["palsar2_tile_r_med_nisar"]) >= 0.80
    assert int(s5["g4_verified"]) == 0
    assert int(s5["s5_nisar_vs_palsar2_n_px"]) == 321917
    assert 0.0 < float(s5["s5_nisar_vs_palsar2_ols_slope"]) < 0.75
    assert 0.0 < float(s5["s5_nisar_vs_palsar2_deming_slope"]) < 0.75


def test_round19_verdict_markdown_zero_cite_tags_and_clean_refs():
    txt = (REPO / "docs/ROUND19_SCIENTIFIC_VERDICT.md").read_text(encoding="utf-8")
    assert not re.search(r"\[cite:\s*ks_|cite:\s*ks_|\bks_[0-9a-f]{6,}", txt), "Leaked internal cite tag in verdict MD!"
    for bad in ("Ghouili", "Yang, X.", "Ben-Romdhane"):
        assert bad not in txt, f"Discredited or uncited reference found in verdict MD: {bad}"
    assert "A3E-C2243" in txt
    assert "7,199.46" in txt
    assert "Mekunu" in txt
    assert "NESZ" in txt


def test_round19_gate4_visual_review_100pct_and_chips():
    lines = [l for l in (REPO / "state/round19_gate4_visual_review.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    recs = [json.loads(l) for l in lines]
    assert len(recs) == 8
    verdicts = [r["gate4_verdict"] for r in recs]
    assert verdicts.count("VERIFIED_BURIED_PALEOCHANNEL") == 1
    assert all("ABSTAIN" not in v.upper() for v in verdicts)
    for r in recs:
        assert r["visual_inspection_completed"] is True
        assert int(r["blank_panels"]) == 0
        chip = REPO / r["chip_path"]
        assert chip.exists() and chip.stat().st_size > 50_000, f"Missing or tiny chip: {chip}"
        chip_manifest = REPO / f"{r['chip_path']}.manifest.json"
        assert chip_manifest.exists()
        assert json.loads(chip_manifest.read_text())["sha256"] == _sha256(chip)


def test_round19_zero_secret_hygiene():
    secret_re = re.compile(r"(eyJ0eXAiOiJKV1Qi|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")
    text_files = [
        "catalog/round19_alos_nisar_11yr_validation.csv",
        "catalog/round19_novelty_audit.csv",
        "catalog/round19_oman_nejd_watershed.geojson",
        "catalog/round19_target_summary.csv",
        "catalog/round19_candidates_audit.csv",
        "state/round19_gate4_visual_review.jsonl",
        "docs/ROUND19_SCIENTIFIC_VERDICT.md",
        "tests/test_round19_watershed_crosssensor.py",
    ]
    for rel in text_files:
        txt = (REPO / rel).read_text(encoding="utf-8")
        if rel.endswith("test_round19_watershed_crosssensor.py"):
            txt = txt.replace("eyJ0eXAiOiJKV1Qi", "").replace("ghp_", "").replace("github_pat_", "")
        assert not secret_re.search(txt), f"Potential secret found in {rel}"
