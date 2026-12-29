"""Round 21 unit, electromagnetic physics, and multi-continent catalog integrity tests."""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from subterra.physics.twolayer_em_model import (
    NISAR_L_FREQ_GHZ,
    attenuation_constant_np_m,
    contrast_compression_secant,
    contrast_compression_slope_local,
    dobson_sand_permittivity,
    evaluate_detectability_phase_grid,
    fresnel_two_way_power_transmissivity,
    hallikainen_sand_permittivity,
    matzler_dry_sand_permittivity,
    noise_free_bg_from_obs_db,
    observed_contrast_db,
    snell_refraction_angle_rad,
    twolayer_backscatter_db,
)
from subterra_sar.ingest.glo30 import glo30_tile_name

REPO_ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# 1. Analytical Two-Layer EM + NESZ Physics Unit Tests
# ---------------------------------------------------------------------------
def test_snell_and_fresnel_brewster_vv_advantage():
    eps_dry = matzler_dry_sand_permittivity()
    assert 2.75 < eps_dry.real < 2.88
    assert eps_dry.imag < 0.0

    # Snell refraction bends steeper toward nadir inside dielectric sand
    theta_t = snell_refraction_angle_rad(40.0, eps_dry.real)
    assert math.degrees(theta_t) < 40.0
    assert math.isclose(math.sin(theta_t) * math.sqrt(eps_dry.real), math.sin(math.radians(40.0)), rel_tol=1e-9)

    # VV two-way transmissivity exceeds HH across NISAR swath (34-47 deg) due to Brewster effect
    for inc in (34.818, 37.402, 46.059):
        t_hh = fresnel_two_way_power_transmissivity(inc, eps_dry, "HH")
        t_vv = fresnel_two_way_power_transmissivity(inc, eps_dry, "VV")
        t_hv = fresnel_two_way_power_transmissivity(inc, eps_dry, "HV")
        assert 0.0 < t_hh < t_hv < t_vv <= 1.0
        adv_db = 10.0 * math.log10(t_vv / t_hh)
        assert 0.50 < adv_db < 1.30


def test_attenuation_and_penetration_depth_dry_quartz_sand():
    eps_dry = matzler_dry_sand_permittivity()
    alpha, kappa_e, delta_p = attenuation_constant_np_m(eps_dry.real, eps_imag=-eps_dry.imag, freq_ghz=NISAR_L_FREQ_GHZ)
    assert math.isclose(kappa_e, 2.0 * alpha, rel_tol=1e-12)
    assert math.isclose(delta_p, 1.0 / kappa_e, rel_tol=1e-12)
    assert 4.0 < delta_p < 8.0  # ~5.66 m at 1.2575 GHz for tan(delta)=0.004


def test_closed_form_nesz_contrast_compression_limits():
    # High headroom limit: C_obs -> C_true, slope -> 1
    c_high = observed_contrast_db(-5.0, -20.0, -50.0)
    assert abs(c_high - (-5.0)) < 0.02
    assert contrast_compression_slope_local(-5.0, -20.0, -50.0) > 0.99

    # Severe thermal-noise dominance: contrast strongly compressed toward 0 dB
    c_low = observed_contrast_db(-5.0, -24.0, -21.8)
    assert -1.8 < c_low < -0.9
    s_low = contrast_compression_slope_local(-5.0, -24.0, -21.8)
    assert 0.10 < s_low < 0.30

    # Secant converges to local slope as C_true -> 0
    assert math.isclose(
        contrast_compression_secant(1e-7, -24.0, -26.0),
        contrast_compression_slope_local(0.0, -24.0, -26.0),
        rel_tol=1e-5,
    )

    # Exact inversion of noise-free background
    bg_obs = 10.0 * math.log10(10.0 ** (-24.0 / 10.0) + 10.0 ** (-30.0 / 10.0))
    assert math.isclose(noise_free_bg_from_obs_db(bg_obs, -30.0), -24.0, abs_tol=1e-9)


def test_twolayer_backscatter_monotonic_in_optical_depth():
    s_thin = twolayer_backscatter_db(37.0, 2.81, 0.05, -27.5, -16.0, -33.7, pol="VV")
    s_mid = twolayer_backscatter_db(37.0, 2.81, 0.50, -27.5, -16.0, -33.7, pol="VV")
    s_thick = twolayer_backscatter_db(37.0, 2.81, 3.00, -27.5, -16.0, -33.7, pol="VV")
    assert s_thin > s_mid > s_thick


def test_detectability_phase_grid_and_dielectric_mixing():
    grid = evaluate_detectability_phase_grid(
        headroom_db_grid=np.linspace(-2.0, 14.0, 17),
        tau_grid=np.linspace(0.0, 1.5, 16),
    )
    assert grid["detectable"].shape == (16, 17)
    # High headroom + thin sand must be detectable; negative headroom or thick sand must not
    assert bool(grid["detectable"][0, -1]) is True
    assert bool(grid["detectable"][0, 0]) is False
    assert bool(grid["detectable"][-1, -1]) is False

    # Wet sand permittivity strictly increases in real and imaginary loss with moisture
    e0_d = dobson_sand_permittivity(0.005)
    e5_d = dobson_sand_permittivity(0.050)
    assert e5_d.real > e0_d.real and (-e5_d.imag) > (-e0_d.imag)
    e0_h = hallikainen_sand_permittivity(0.005)
    e5_h = hallikainen_sand_permittivity(0.050)
    assert e5_h.real > e0_h.real and (-e5_h.imag) > (-e0_h.imag)


def test_glo30_tile_name_four_hemispheres():
    assert glo30_tile_name(22, 29) == "Copernicus_DSM_COG_10_N22_00_E029_00_DEM"
    assert glo30_tile_name(20, -16) == "Copernicus_DSM_COG_10_N20_00_W016_00_DEM"
    assert glo30_tile_name(-24, -70) == "Copernicus_DSM_COG_10_S24_00_W070_00_DEM"
    assert glo30_tile_name(-24, 15) == "Copernicus_DSM_COG_10_S24_00_E015_00_DEM"


# ---------------------------------------------------------------------------
# 2. Round 21 Catalog, Calibration, Dielectric Inversion & Manifest Integrity
# ---------------------------------------------------------------------------
def _verify_manifest(artifact: Path) -> None:
    assert artifact.exists() and artifact.stat().st_size > 0, f"Missing artifact: {artifact}"
    mp = Path(str(artifact) + ".manifest.json")
    assert mp.exists(), f"Missing manifest sidecar: {mp}"
    meta = json.loads(mp.read_text())
    actual_sha = hashlib.sha256(artifact.read_bytes()).hexdigest()
    expected_sha = meta.get("sha256") or meta.get("artifact_sha256")
    assert expected_sha == actual_sha, f"SHA-256 mismatch on {artifact.name}"


def test_round21_manifests_all_valid():
    artifacts = [
        REPO_ROOT / "catalog/round21_cyclone_dielectric_inversion.csv",
        REPO_ROOT / "catalog/round21_global_cmr_census.csv",
        REPO_ROOT / "catalog/round21_global_hdf5_nesz_calibration.csv",
        REPO_ROOT / "catalog/round21_gate4_audit.jsonl",
        REPO_ROOT / "catalog/round21_global_ood_candidates_audit.csv",
        REPO_ROOT / "catalog/round21_global_ood_target_summary.csv",
        REPO_ROOT / "catalog/round21_global_ood_verified.geojson",
        REPO_ROOT / "outputs/figures/round21_fig1_twolayer_em_nesz_theory_vs_obs.png",
        REPO_ROOT / "outputs/figures/round21_fig1_twolayer_em_nesz_theory_vs_obs.svg",
        REPO_ROOT / "outputs/figures/round21_fig2_cyclone_dielectric_inversion.png",
        REPO_ROOT / "outputs/figures/round21_fig2_cyclone_dielectric_inversion.svg",
        REPO_ROOT / "outputs/figures/round21_fig3_global_ood_validation_triptych.png",
        REPO_ROOT / "outputs/figures/round21_fig3_global_ood_validation_triptych.svg",
        REPO_ROOT / "outputs/figures/round21_fig4_global_catalog_summary.png",
        REPO_ROOT / "outputs/figures/round21_fig4_global_catalog_summary.svg",
    ]
    for art in artifacts:
        _verify_manifest(art)


def test_round21_nine_tile_nesz_zero_free_parameter_parity():
    df = pd.read_csv(REPO_ROOT / "catalog/round21_global_hdf5_nesz_calibration.csv")
    assert len(df) == 19
    assert df["target_id"].nunique() == 9
    c_rmse = float(np.sqrt(np.mean((df["c_pred_dark_tail_db"] - df["c_obs_dark_tail_db"]) ** 2)))
    d_rmse = float(np.sqrt(np.mean((df["deming_pred"] - df["deming_obs"]) ** 2)))
    assert c_rmse < 0.50
    assert d_rmse < 0.10


def test_round21_cyclone_dielectric_inversion_h1_beats_h2():
    df = pd.read_csv(REPO_ROOT / "catalog/round21_cyclone_dielectric_inversion.csv")
    assert len(df) == 51
    oman = df[df["region"] == "Oman_Dhofar_Nejd"]
    sel = df[df["region"] == "Selima_Control"]
    assert len(oman) == 48 and oman["candidate_id"].nunique() == 16
    assert len(sel) == 3 and sel["candidate_id"].nunique() == 1

    # Oman optical depth perturbation is strongly positive; Selima control stays near zero
    assert float(oman["delta_tau_mle"].median()) > 0.35
    assert float(sel["delta_tau_mle"].median()) < 0.05

    # Joint HH+HV RMSE: H1 strictly beats H2b (Oh 1992) and H2a (SPM/IEM)
    r_h1 = float(np.sqrt(0.5 * (np.mean((oman["delta_int_hh_db"] - oman["h1_pred_hh_db"]) ** 2) + np.mean((oman["delta_int_hv_db"] - oman["h1_pred_hv_db"]) ** 2))))
    r_h2b = float(np.sqrt(0.5 * (np.mean((oman["delta_int_hh_db"] - oman["h2b_oh92_pred_hh_db"]) ** 2) + np.mean((oman["delta_int_hv_db"] - oman["h2b_oh92_pred_hv_db"]) ** 2))))
    r_h2a = float(np.sqrt(0.5 * (np.mean((oman["delta_int_hh_db"] - oman["h2a_spm_pred_hh_db"]) ** 2) + np.mean((oman["delta_int_hv_db"] - oman["h2a_spm_pred_hv_db"]) ** 2))))
    assert r_h1 < 0.35 < r_h2b < r_h2a


def test_round21_global_ood_audit_gate4_and_deduplication():
    summary = pd.read_csv(REPO_ROOT / "catalog/round21_global_ood_target_summary.csv")
    cands = pd.read_csv(REPO_ROOT / "catalog/round21_global_ood_candidates_audit.csv")
    gate4_rows = [json.loads(line) for line in (REPO_ROOT / "catalog/round21_gate4_audit.jsonl").read_text().splitlines() if line.strip()]
    gj = json.loads((REPO_ROOT / "catalog/round21_global_ood_verified.geojson").read_text())

    assert len(summary) == 3
    assert bool(summary["osm_r11m4_enclosed"].all()) is True
    assert int(summary["n_gate4_abstentions"].sum()) == 0
    assert int(summary["n_gate4_inspected"].sum()) == 14
    assert len(gate4_rows) == 14
    assert all(r["inspected_via_view_file"] is True for r in gate4_rows)

    # Every pre_g4_pass candidate has a matching Gate-4 JSONL entry and proof PNG on disk
    pre_g4 = cands[cands["pre_g4_pass"] == True]
    assert len(pre_g4) == 14
    assert set(pre_g4["candidate_id"]) == {r["candidate_id"] for r in gate4_rows}
    for r in gate4_rows:
        assert (REPO_ROOT / r["chip_path"]).exists()

    # Strict cross-tile deduplication & depth_estimate_m == null
    verified = cands[cands["gate4_pass"] == True]
    assert len(verified) == 1
    row = verified.iloc[0]
    assert row["candidate_id"] == "G1_BirSafsaf_Tushka_0005-MS-DARK-C1935"
    assert row["novelty_class"] == "CROSS_TILE_REPLICATION_OF_S5_BIR_SAFSAF_TRUNK"
    assert float(row["overlap_with_s5_500m_frac"]) == 1.0
    assert float(row["deduplicated_new_km"]) == 0.0
    assert pd.isna(row["depth_estimate_m"])

    # GeoJSON check
    reach_feats = [f for f in gj["features"] if f["properties"].get("feature_type") == "VERIFIED_BURIED_PALEOCHANNEL"]
    assert len(reach_feats) == 1
    assert reach_feats[0]["properties"]["depth_estimate_m"] is None


def test_round21_physics_verdict_hygiene_and_no_leaks():
    doc = (REPO_ROOT / "docs/ROUND21_PHYSICS_VERDICT.md").read_text()
    assert len(doc) > 5000
    # Zero internal cite tokens or software-engineering jargon
    assert "cite: ks_" not in doc
    assert not re.search(r"\bks_[0-9a-f]{6,}", doc)
    for forbidden in ("modality firewall", "v3.0.0", "360 tests", "R15M3", "R18M1", "R16M1", "R11M4", "R20M1"):
        assert forbidden.lower() not in doc.lower(), f"Forbidden jargon/code found: {forbidden}"
    # Zero JWT or PAT secret leaks
    assert "eyJ" not in doc
    assert "ghp_" not in doc
