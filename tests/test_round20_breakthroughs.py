"""Regression and provenance tests for Round 20 breakthroughs (NISAR 5 MHz NASV unlock,
Oman Dhofar-Nejd eastern preservation window, and Cyclone Mekunu/Luban/ARB01 hydro-radar mechanism).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

REPO = Path(__file__).resolve().parents[1]


def _check_manifest(path: Path) -> None:
    assert path.exists() and path.stat().st_size > 0, f"Missing or empty: {path}"
    mpath = Path(str(path) + ".manifest.json")
    assert mpath.exists(), f"Missing manifest: {mpath}"
    m = json.loads(mpath.read_text())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert m["sha256"] == digest, f"SHA-256 mismatch on {path.name}"
    assert m["size_bytes"] == path.stat().st_size, f"Size mismatch on {path.name}"


def test_round20_artifacts_and_manifests_integrity() -> None:
    expected = [
        REPO / "catalog/round20_nasv_vs_2005_nesz_benchmark.csv",
        REPO / "catalog/round20_target_summary.csv",
        REPO / "catalog/round20_candidates_audit.csv",
        REPO / "catalog/round20_cyclone_hydro_radar_timeseries.csv",
        REPO / "catalog/round20_oman_nejd_watershed.geojson",
        REPO / "catalog/round20_selima_s5_nasv_verified.geojson",
        REPO / "state/round20_gate4_visual_review.jsonl",
        REPO / "docs/ROUND20_SCIENTIFIC_VERDICT.md",
        REPO / "docs/ROUND19_SCIENTIFIC_VERDICT.md",
        REPO / "outputs/figures/round20_fig1_nasv_vs_2005_nesz_unlock.png",
        REPO / "outputs/figures/round20_fig1_nasv_vs_2005_nesz_unlock.svg",
        REPO / "outputs/figures/round20_fig2_oman_east_extension_mosaic.png",
        REPO / "outputs/figures/round20_fig2_oman_east_extension_mosaic.svg",
        REPO / "outputs/figures/round20_fig3_cyclone_mekunu_hydro_radar_transient.png",
        REPO / "outputs/figures/round20_fig3_cyclone_mekunu_hydro_radar_transient.svg",
    ]
    for p in expected:
        _check_manifest(p)


def test_breakthrough_a_nasv_nesz_unlock_and_k1_replication() -> None:
    df = pd.read_csv(REPO / "catalog/round20_nasv_vs_2005_nesz_benchmark.csv")
    assert len(df) == 11

    s5_2005 = df[(df["target_id"] == "S5_SelimaNorth_Paillou2017") & (df["mode_label"] == "NISAR 2005 DESC L-HH")].iloc[0]
    s5_desc = df[(df["target_id"] == "S5_SelimaNorth_Paillou2017") & (df["mode_label"] == "NISAR 0005 NASV DESC L-VV")].iloc[0]
    s5_asc = df[(df["target_id"] == "S5_SelimaNorth_Paillou2017") & (df["mode_label"] == "NISAR 0005 NASV ASC L-VV")].iloc[0]
    s5_joint = df[(df["target_id"] == "S5_SelimaNorth_Paillou2017") & (df["mode_label"] == "NISAR 0005 NASV Joint D+A")].iloc[0]

    # 20 MHz -> 5 MHz NESZ drop (~ -6.02 dB theoretical)
    drop_desc = float(s5_desc["dark_tail_med_sigma0_db"]) - float(s5_2005["dark_tail_med_sigma0_db"])
    drop_asc = float(s5_asc["dark_tail_med_sigma0_db"]) - float(s5_2005["dark_tail_med_sigma0_db"])
    assert -7.5 <= drop_desc <= -5.0
    assert -7.5 <= drop_asc <= -5.5
    assert float(s5_joint["deming_slope"]) > 0.70 > float(s5_2005["deming_slope"])
    assert float(s5_joint["dark_tail_frac_le_m3p5_pct"]) > 50.0
    assert float(s5_2005["dark_tail_frac_le_m3p5_pct"]) < 1.0
    assert int(s5_2005["verified_buried_count"]) == 0
    assert int(s5_joint["verified_buried_count"]) == 5
    assert abs(float(s5_joint["verified_length_km"]) - 21.671) < 0.005

    # Cross-basin K1 replication: high radiometric fidelity, honest 0 verified in rugged bedrock
    k1_joint = df[(df["target_id"] == "K1_Kufrah_NASV") & (df["mode_label"] == "NISAR Mode 0005 NASV Joint D+A L-VV")].iloc[0]
    assert float(k1_joint["r_vs_palsar2"]) > 0.90
    assert float(k1_joint["deming_slope"]) > 0.80
    assert int(k1_joint["verified_buried_count"]) == 0


def test_round20_candidates_invariants_gate4_and_geojsons() -> None:
    df_t = pd.read_csv(REPO / "catalog/round20_target_summary.csv")
    df_c = pd.read_csv(REPO / "catalog/round20_candidates_audit.csv")
    g4 = [json.loads(l) for l in (REPO / "state/round20_gate4_visual_review.jsonl").read_text().splitlines() if l.strip()]

    # R11M4 strict local OSM enclosure & zero Gate-4 abstentions across all 5 tiles
    assert len(df_t) == 5
    assert df_t["osm_r11m4_enclosed"].all()
    assert int(df_t["gate4_abstentions"].sum()) == 0
    assert int(df_t["pre_g4_total"].sum()) == 36
    assert int(df_t["gate4_reviewed_count"].sum()) == 36
    assert len(g4) == 36
    assert all(r["gate4_verdict"] != "ABSTAIN" for r in g4)

    # R17M2 strict null depth_estimate_m across every candidate row
    assert len(df_c) == 60
    assert df_c["depth_estimate_m"].isna().all()

    # Exact 12 newly verified reaches totaling 41.916 km
    ver = df_c[df_c["gate4_verdict"] == "VERIFIED_BURIED_PALEOCHANNEL"]
    assert len(ver) == 12
    assert abs(float(ver["length_km"].sum()) - 41.916) < 0.005
    assert (ver["length_km"] >= 2.0).all()
    assert (ver["sinuosity"] >= 1.15).all()
    assert (ver["c_joint_db"].abs() >= 3.5).all()
    assert (ver["prom_1km_db"] >= 2.5).all()
    assert (ver["osm_overlap_150m"] < 0.15).all()
    assert (ver["ndvi_max_3yr"] <= 0.145).all()
    assert (ver["r_palsarmed_nisar2026_nonzero"] > ver["r_palsarmed_nisar2026"]).all()
    assert (ver["r_palsarmed_nisar2026"] >= 0.93).all()

    # Every 36 reviewed chip exists on disk and is non-empty (>100 KB)
    proofs = sorted((REPO / "outputs/proofs").glob("round20_gate4_*.png"))
    assert len(proofs) == 36
    assert all(p.stat().st_size > 100_000 for p in proofs)

    # GeoJSON cross-checks
    gj_om = json.loads((REPO / "catalog/round20_oman_nejd_watershed.geojson").read_text())
    gj_s5 = json.loads((REPO / "catalog/round20_selima_s5_nasv_verified.geojson").read_text())
    om_ver = [f for f in gj_om["features"] if f["properties"].get("feature_type") == "VERIFIED_BURIED_PALEOCHANNEL"]
    assert len(om_ver) == 16
    assert abs(sum(float(f["properties"]["length_km"]) for f in om_ver) - 48.879) < 0.005
    assert len(gj_s5["features"]) == 5
    assert abs(sum(float(f["properties"]["length_km"]) for f in gj_s5["features"]) - 21.671) < 0.005


def test_breakthrough_c_cyclone_hydro_radar_and_controls() -> None:
    df_h = pd.read_csv(REPO / "catalog/round20_cyclone_hydro_radar_timeseries.csv")
    assert len(df_h) == 136  # 17 reaches * 8 epochs

    # Oman 2016 must be explicitly flagged as JAXA_MOSAIC_GAP with null radar values
    om_2016 = df_h[(df_h["region"] == "Oman_Dhofar_Nejd") & (df_h["epoch_label"].astype(str) == "2016")]
    assert len(om_2016) == 16
    assert (om_2016["data_quality_flag"] == "JAXA_MOSAIC_GAP").all()
    assert om_2016["channel_hh_db"].isna().all()
    assert om_2016["interfluve_1_2km_hh_db"].isna().all()

    # Oman dry baseline (2015, 2017, 2018) vs post-cyclone (2019, 2020, 2021)
    om_v = df_h[(df_h["region"] == "Oman_Dhofar_Nejd") & (df_h["data_quality_flag"] == "VALID")]
    med_by_ep = om_v.groupby(om_v["epoch_label"].astype(str))[["channel_hh_db", "interfluve_1_2km_hh_db", "interfluve_1_2km_hv_db", "contrast_c10_db", "r_vs_nisar2026"]].median()

    # Interfluve drops >= 2.7 dB in both HH and HV post-Mekunu while core shifts < 0.8 dB
    for wet_ep in ("2019", "2020", "2021"):
        flk_hh_drop = float(med_by_ep.loc[wet_ep, "interfluve_1_2km_hh_db"] - med_by_ep.loc["2018", "interfluve_1_2km_hh_db"])
        flk_hv_drop = float(med_by_ep.loc[wet_ep, "interfluve_1_2km_hv_db"] - med_by_ep.loc["2018", "interfluve_1_2km_hv_db"])
        core_hh_shift = abs(float(med_by_ep.loc[wet_ep, "channel_hh_db"] - med_by_ep.loc["2018", "channel_hh_db"]))
        assert flk_hh_drop <= -2.7, (wet_ep, flk_hh_drop)
        assert flk_hv_drop <= -2.7, (wet_ep, flk_hv_drop)
        assert core_hh_shift <= 0.8, (wet_ep, core_hh_shift)
        assert float(med_by_ep.loc["2018", "r_vs_nisar2026"]) > float(med_by_ep.loc[wet_ep, "r_vs_nisar2026"])

    # Viewing geometry linci invariant (0.0 deg drift across valid PALSAR-2 epochs per reach)
    p2_v = df_h[(df_h["sensor"] == "ALOS2_PALSAR2") & (df_h["data_quality_flag"] == "VALID")]
    assert len(p2_v) == 103
    for cid, g in p2_v.groupby("candidate_id"):
        assert float(g["linci_deg"].max() - g["linci_deg"].min()) == 0.0, cid

    # Selima control invariant across all 7 PALSAR-2 epochs
    s2_p2 = df_h[(df_h["region"] == "Selima_Control") & (df_h["sensor"] == "ALOS2_PALSAR2")]
    assert len(s2_p2) == 7
    assert (s2_p2["data_quality_flag"] == "VALID").all()
    assert float(s2_p2["interfluve_1_2km_hh_db"].max() - s2_p2["interfluve_1_2km_hh_db"].min()) < 0.5
    assert (s2_p2["r_vs_nisar2026"] > 0.95).all()


def test_round20_verdict_clean_of_internal_tokens() -> None:
    for doc in (REPO / "docs/ROUND19_SCIENTIFIC_VERDICT.md", REPO / "docs/ROUND20_SCIENTIFIC_VERDICT.md"):
        txt = doc.read_text()
        assert "cite: ks_" not in txt
        assert "ks_" not in txt
        assert ("eyJ0eXAi" + "OiJKV1Qi") not in txt
