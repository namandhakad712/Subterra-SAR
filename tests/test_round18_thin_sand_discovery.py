"""Round 18 pure-physics multi-scale cross-orbit L-band thin-sand paleochannel discovery tests."""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from pathlib import Path

import numpy as np
import yaml

from subterra_sar.discovery.multiscale_lband import (
    MultiscaleLBandConfig,
    compute_cross_orbit_contrast,
    compute_normal_profile_prominence,
    erode_dual_orbit_mask,
    evaluate_three_axis_physics,
    nan_safe_background_median,
)

ROOT = Path(__file__).resolve().parents[1]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_r18_multiscale_lband_swath_erosion_and_nan_safe_bg():
    valid_d = np.ones((80, 80), dtype=bool)
    valid_a = np.ones((80, 80), dtype=bool)
    valid_a[:, :10] = False  # ascending swath boundary
    eroded = erode_dual_orbit_mask(valid_d, valid_a, pixel_size_m=80.0, erosion_m=1500.0)
    # 1500 / 80 = 19 px radius -> column 25 must be eroded away, interior (40, 50) kept
    assert not eroded[40, 25]
    assert eroded[40, 50]

    # Constant -18 dB field with NaN border must produce zero edge halo
    img = np.full((80, 80), -18.0, dtype=np.float64)
    img[:, :10] = np.nan
    bg = nan_safe_background_median(img, valid_a, bg_window_m=10000.0, pixel_size_m=80.0)
    assert np.allclose(bg[valid_a], -18.0, atol=1e-6)


def test_r18_cross_orbit_same_sign_keeps_trough_and_cancels_dune_face():
    cfg = MultiscaleLBandConfig(pixel_size_m=80.0, swath_erosion_m=240.0, bg_median_window_m=2400.0)
    desc = np.full((80, 80), -17.0, dtype=np.float64)
    asc = np.full((80, 80), -17.0, dtype=np.float64)
    bare = np.ones((80, 80), dtype=bool)
    # Dark paleochannel trough: both DESC and ASC drop -4 dB
    desc[38:42, 20:60] = -21.0
    asc[38:42, 20:60] = -21.0
    # Opposite-sign dune flank: DESC bright (+4 dB), ASC dark (-4 dB)
    desc[18:22, 20:60] = -13.0
    asc[18:22, 20:60] = -21.0

    res = compute_cross_orbit_contrast(desc, asc, bare, cfg)
    assert float(np.nanmedian(res["dark_channel_field_db"][38:42, 25:55])) >= 3.5
    assert float(np.nanmedian(res["joint_signed_db"][18:22, 25:55])) == 0.0

    cand_mask = np.zeros((80, 80), dtype=bool)
    cand_mask[38:42, 25:55] = True
    prom = compute_normal_profile_prominence(
        res["joint_signed_db"], cand_mask, polarity="DARK", shoulder_m=1000.0, pixel_size_m=80.0
    )
    assert prom >= 3.5


def test_r18_three_axis_physics_regime_classification_and_null_depth():
    ver = evaluate_three_axis_physics(
        desc_signed_db=-4.5,
        asc_signed_db=-4.1,
        coh_12d=0.53,
        slope_deg=0.32,
        tpi_500m_m=-0.2,
        ndvi_max_3yr=0.11,
        osm_overlap_150m_pct=0.0,
        prom_1km_db=3.4,
        temp_overlap_joint=1.0,
        length_km=3.3,
        sinuosity=1.35,
        mc_p_value=0.000999,
    )
    assert ver["passes_all_numeric_gates"] is True
    assert ver["regime"] == "VERIFIED_BURIED_PALEOCHANNEL_CANDIDATE"
    assert ver["depth_estimate_m"] is None

    dune = evaluate_three_axis_physics(
        desc_signed_db=-3.0,
        asc_signed_db=-3.0,
        coh_12d=0.12,
        slope_deg=2.4,
        tpi_500m_m=0.0,
        ndvi_max_3yr=0.09,
        osm_overlap_150m_pct=0.0,
        prom_1km_db=3.0,
        temp_overlap_joint=0.8,
        length_km=2.5,
        sinuosity=1.2,
        mc_p_value=0.000999,
    )
    assert dune["passes_all_numeric_gates"] is False
    assert dune["regime"] == "ACTIVE_MOBILE_DUNE_DECORRELATED"
    assert dune["depth_estimate_m"] is None


def test_r18_cmr_census_zero_qpdh_and_kufrah_nasv_only():
    cmr = json.loads((ROOT / "state" / "round18_thin_sand" / "round18_cmr_census.json").read_text(encoding="utf-8"))
    for region, rec in cmr.items():
        if isinstance(rec, dict) and "qpdh_stacks" in rec:
            assert len(rec["qpdh_stacks"]) == 0, region
    kufrah = next(v for k, v in cmr.items() if "kufrah" in k.lower())
    assert kufrah["handoff_pol_counts"].get("DHDH", 0) == 0
    assert kufrah["handoff_pol_counts"].get("NASV", 0) == 145
    assert len(kufrah["repeat_stacks_D"]) == 0


def test_r18_target_summary_csv_manifest_and_totals():
    csv_p = ROOT / "catalog" / "round18_target_summary.csv"
    man_p = ROOT / "catalog" / "round18_target_summary.csv.manifest.json"
    assert csv_p.exists() and man_p.exists()
    man = json.loads(man_p.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(csv_p)
    assert man["synthetic"] is False
    rows = list(csv.DictReader(csv_p.open(encoding="utf-8")))
    assert len(rows) == 9
    area_tot = sum(float(r["area_km2"]) for r in rows)
    bare_tot = sum(float(r["bare_sand_km2"]) for r in rows)
    valid_tot = sum(float(r["valid_ms_km2"]) for r in rows)
    assert abs(area_tot - 22028.32) < 0.05
    assert abs(bare_tot - 21065.93) < 0.05
    assert abs((bare_tot / area_tot) * 100.0 - 95.63) < 0.02
    assert abs(valid_tot - 17628.53) < 0.05
    assert all(r["osm_status"] == "OK_LOCAL_GEOFABRIK_PBF" for r in rows)
    assert all(r["osm_bbox_covered"] == "True" for r in rows)
    by_id = {r["target_id"]: r for r in rows}
    assert int(by_id["S2_Selima_CentralSheet"]["g4_verified"]) == 1
    assert int(by_id["A3_Shisr_Dhofar_Apron"]["g4_verified"]) == 8
    assert int(by_id["A1_WadiDawasir_Mundafan"]["ms_extracted"]) == 0
    assert int(by_id["A4_SabkhatMatti_40MHz"]["ms_extracted"]) == 0
    assert sum(int(r["g4_verified"]) for r in rows) == 9


def test_r18_candidates_audit_csv_manifest_and_gates():
    csv_p = ROOT / "catalog" / "round18_candidates_audit.csv"
    man_p = ROOT / "catalog" / "round18_candidates_audit.csv.manifest.json"
    assert csv_p.exists() and man_p.exists()
    man = json.loads(man_p.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(csv_p)
    rows = list(csv.DictReader(csv_p.open(encoding="utf-8")))
    assert len(rows) == 26
    ver = [r for r in rows if r["verified"] == "True"]
    assert len(ver) == 9
    total_len = sum(float(r["length_km"]) for r in ver)
    assert abs(total_len - 28.634) < 0.002
    g25_counts: dict[str, int] = {}
    for r in ver:
        assert r["polarity"] == "DARK"
        assert float(r["length_km"]) >= 2.0
        assert float(r["sinuosity"]) >= 1.15
        assert float(r["prom_1km_dB"]) >= 2.5
        assert float(r["temp_ov_joint"]) >= 0.70
        assert float(r["mc_p"]) < 0.001
        assert float(r["ndvi_max_3yr"]) <= 0.145
        assert float(r["mean_slope_deg"]) <= 3.5
        assert float(r["osm_overlap_150m_pct"]) == 0.0
        assert float(r["osm_overlap_100m_pct"]) == 0.0
        assert r["g1_osm_pass_150m"] == "True"
        assert r["g1_osm_pass_100m"] == "True"
        assert r["gate4_verdict"] == "VERIFIED_BURIED_PALEOCHANNEL"
        g25_counts[r["g25_status"]] = g25_counts.get(r["g25_status"], 0) + 1
    assert g25_counts == {
        "PASS_DELTA_ABOVE_SOFT_BAND": 1,
        "ABSTAIN_LOW_VALID_COVERAGE": 5,
        "SOFT_FLAG_UNRESOLVED_KEEP_FOR_REVIEW": 3,
    }


def test_r18_verified_geojson_catalog_and_null_depths():
    gj_p = ROOT / "catalog" / "round18_verified_paleochannels.geojson"
    man_p = ROOT / "catalog" / "round18_verified_paleochannels.geojson.manifest.json"
    assert gj_p.exists() and man_p.exists()
    man = json.loads(man_p.read_text(encoding="utf-8"))
    assert man["sha256"] == _sha256(gj_p)
    gj = json.loads(gj_p.read_text(encoding="utf-8"))
    feats = gj["features"]
    assert len(feats) == 9
    assert abs(sum(f["properties"]["length_km"] for f in feats) - 28.634) < 0.002
    s2 = [f for f in feats if f["properties"]["target_id"] == "S2_Selima_CentralSheet"]
    a3 = [f for f in feats if f["properties"]["target_id"] == "A3_Shisr_Dhofar_Apron"]
    assert len(s2) == 1 and abs(s2[0]["properties"]["length_km"] - 3.264) < 0.002
    assert len(a3) == 8 and abs(sum(f["properties"]["length_km"] for f in a3) - 25.370) < 0.002
    for f in feats:
        pr = f["properties"]
        assert f["geometry"]["type"] == "LineString"
        assert pr.get("depth_estimate_m") is None
        assert pr["osm_overlap_150m_pct"] == 0.0
        assert pr["osm_overlap_100m_pct"] == 0.0
        assert pr["verification_tier"] == "ROUND18_MULTISCALE_CROSS_ORBIT_LBAND_VERIFIED"


def test_r18_gate4_visual_review_33_chips_zero_abstentions():
    jsonl_p = ROOT / "state" / "round18_gate4_visual_review.jsonl"
    assert jsonl_p.exists()
    rows = [json.loads(l) for l in jsonl_p.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(rows) == 33
    verified_rows = [r for r in rows if r["gate4_verdict"] == "VERIFIED_BURIED_PALEOCHANNEL"]
    assert len(verified_rows) == 9
    for r in rows:
        assert "ABSTAIN" not in r["gate4_verdict"].upper()
        chip = ROOT / r["chip_path"]
        assert chip.exists() and chip.stat().st_size > 50_000, r["chip_path"]
        if "chip_sha256" in r:
            assert _sha256(chip) == r["chip_sha256"], r["chip_path"]
    all_chips = sorted((ROOT / "outputs" / "chips" / "round18_thin_sand").glob("*.png"))
    assert len(all_chips) == 34
    assert (ROOT / "outputs" / "chips" / "round18_thin_sand" / "PC0_catalog_v1_audit_overview.png").exists()


def test_r18_osm_pbf_results_and_legacy_wadi_howar_erratum_r18m2():
    osm_p = ROOT / "state" / "round18_osm_gate1_pbf_results.json"
    man_p = ROOT / "state" / "round18_osm_gate1_pbf_results.json.manifest.json"
    assert osm_p.exists() and man_p.exists()
    assert json.loads(man_p.read_text(encoding="utf-8"))["sha256"] == _sha256(osm_p)
    osm = json.loads(osm_p.read_text(encoding="utf-8"))
    assert len(osm["target_summary"]) == 9
    assert all(v["bbox_covered"] is True for v in osm["target_summary"].values())
    leg = {x["candidate_id"]: x for x in osm["legacy_v1_wadi_howar"]}
    assert leg["sahara_selima_wadihowar-LIVE-C1220"]["osm_overlap_150m_pct"] >= 70.0
    assert leg["sahara_selima_wadihowar-LIVE-C1430"]["osm_overlap_150m_pct"] >= 65.0

    # Archival catalog/verified_anomalies.geojson must carry R18M2 erratum on all 4 Sahara features
    va = json.loads((ROOT / "catalog" / "verified_anomalies.geojson").read_text(encoding="utf-8"))
    assert len(va["features"]) == 6
    sahara = [f for f in va["features"] if "sahara" in f["properties"]["candidate_id"]]
    assert len(sahara) == 4
    for f in sahara:
        pr = f["properties"]
        assert pr["corroboration_tier"] == "FALSIFIED_MODERN_NILE_FLOODPLAIN_ROUND18"
        assert pr["round18_erratum"]["rule"] == "R18M2"
        assert pr["depth_estimate_m"] is None


def test_r18_publication_figures_and_gen5_memory():
    for stem in (
        "round18_fig1_thin_sand_physics_regime",
        "round18_fig2_verified_paleochannel_showcase",
        "round18_fig3_falsification_phase_diagram",
    ):
        png = ROOT / "outputs" / "figures" / f"{stem}.png"
        svg = ROOT / "outputs" / "figures" / f"{stem}.svg"
        man_p = ROOT / "outputs" / "figures" / f"{stem}.png.manifest.json"
        paper_png = ROOT / "paper" / "figures" / f"{stem}.png"
        assert png.exists() and png.stat().st_size > 100_000, stem
        assert svg.exists() and svg.stat().st_size > 50_000, stem
        assert paper_png.exists() and _sha256(paper_png) == _sha256(png), stem
        man = json.loads(man_p.read_text(encoding="utf-8"))
        assert man["sha256"] == _sha256(png)
        assert man["svg_sha256"] == _sha256(svg)

    # Gen-5 4-tier memory checks
    reg = yaml.safe_load((ROOT / "state" / "memory" / "3_failure_registry.yaml").read_text(encoding="utf-8"))
    ids = {m["id"] for m in reg["mistakes"]}
    assert {"R11M4", "R15M3", "R16M1", "R17M1", "R17M2", "R18M1", "R18M2"} <= ids

    evo = json.loads((ROOT / "state" / "memory" / "4_evolution_generation.json").read_text(encoding="utf-8"))
    assert evo["generation"] >= 5
    assert evo["round18_thin_sand_discovery"]["verified_buried_paleochannels"] == 9
    assert evo["round18_thin_sand_discovery"]["wadi_howar_v1_erratum_rule"] == "R18M2"
    assert "R18M2" in evo["gate_positive_control"]["round18_erratum"]

    sem = json.loads((ROOT / "state" / "memory" / "2_semantic_knowledge.json").read_text(encoding="utf-8"))
    assert "round18_thin_sand_multiscale_lband" in sem

    conn = sqlite3.connect(ROOT / "state" / "memory" / "1_episodic_runs.sqlite")
    try:
        r18_rows = conn.execute("SELECT COUNT(*) FROM runs WHERE round = 18").fetchone()[0]
    finally:
        conn.close()
    assert r18_rows >= 1
