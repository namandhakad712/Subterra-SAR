"""Adversarial falsification gate tests (blueprint Section 4.1 Steps 4-5).

Written BEFORE implementation (TDD). Uses the synthetic validation scene
harness (clearly labelled non-flight data) to prove that:
  * a straight synthetic road/pipeline (SI=1.01) is rejected by Gate 1,
  * a steep dune-flank artifact is rejected by Gate 2,
  * a vegetated canal is rejected by Gate 3,
  * a swath seam is flagged by the Gate 4 deterministic surrogate,
  * only the true buried channel survives Gates 1-4 + Monte Carlo truth
    verification at p < 0.001 with temporal persistence.
"""
import numpy as np
import pytest

from subterra_sar.orchestrator import run_synthetic_validation
from subterra_sar.discovery.adversarial_falsifier import (
    gate1_infrastructure,
    gate3_moisture,
    gate4_multimodal_review,
    make_gate_context,
)
from subterra_sar.audit.truth_verifier import (
    monte_carlo_spatial_test,
    temporal_persistence,
)
from subterra_sar.physics.radiometry import lin_to_db
from subterra_sar.sim.synthetic_scene import make_channel_only_scene


THAR_CFG = {
    "id": "thar_jaisalmer_core",
    "name": "Jaisalmer-Bikaner Parabolic Dune Corridor (Thar Desert)",
    "bbox": [70.35, 26.65, 71.15, 27.35],
    "max_ndvi": 0.14,
    "max_precip_7d_mm": 2.0,
    "max_slope_deg": 12.0,
}


@pytest.fixture(scope="module")
def validation_run(tmp_path_factory):
    """Full synthetic (non-flight) validation run over the Thar target."""
    out_dir = tmp_path_factory.mktemp("validation")
    return run_synthetic_validation(THAR_CFG, seed=42, out_dir=str(out_dir))


# ----------------------------------------------------------- Gate behaviour
def test_raw_candidates_and_prefilter(validation_run):
    vr = validation_run
    # Four engineered feature classes must reach the gate stage
    assert len(vr["candidates"]) >= 4
    assert vr["raw_components"] >= 4


def test_gate1_rejects_straight_pipeline(validation_run):
    codes = [r["code"] for r in validation_run["rejections"]]
    assert "ANTHROPOGENIC_INFRASTRUCTURE" in codes


def test_gate2_rejects_dune_artifact(validation_run):
    codes = [r["code"] for r in validation_run["rejections"]]
    assert "TOPOGRAPHIC_DUNE_ARTIFACT" in codes


def test_gate3_rejects_vegetated_canal(validation_run):
    codes = [r["code"] for r in validation_run["rejections"]]
    assert "SURFACE_VEGETATION_OR_MOISTURE" in codes


def test_true_channel_survives_all_gates(validation_run):
    screened = validation_run["screened"]
    assert any(c["is_truth_channel"] for c in screened)


def test_monte_carlo_p_below_001(validation_run):
    verified = validation_run["verified"]
    assert len(verified) == 1
    v = verified[0]
    assert v["monte_carlo"]["p_value"] < 0.001
    assert v["temporal_persistence"]["pass"] is True
    assert v["properties"]["sinuosity"] >= 1.15


def test_verified_feature_depth_estimate(validation_run):
    v = validation_run["verified"][0]
    depth = v["properties"]["depth_estimate_m"]
    # Round-9: injected truth channel contrast +7.5 dB HH (INSIDE the
    # Schaber 1986 physical band 3.5-9.5 dB) -> injected truth depth
    # 1.35 m (d = dB * delta_p / 17.37 = 7.5 * 3.18 / 17.37).  The SPAN
    # differential folds in the cross-pol/VV contributions of the rough
    # gravel bed, so the recovered Span delta (~6.4 dB) and the idealized
    # depth estimate (~1.2 m) carry a small negative bias vs the HH-only
    # injection; the estimator stays a first-order idealization and the
    # bias is documented, not hidden.
    assert depth == pytest.approx(1.2, abs=0.4)  # injected truth depth 1.35 m


def test_rejection_audit_records_complete(validation_run):
    for r in validation_run["rejections"]:
        assert r["gate"] in ("GATE1", "GATE2", "GATE3", "GATE4")
        assert "code" in r and "metrics" in r and "candidate_id" in r


# ------------------------------------------------------- unit-level gates
class _FakeCand:
    """Minimal candidate stub exercising gate internals directly."""


def test_gate1_unit_straight_road_si_101():
    from shapely.geometry import LineString
    cand = _FakeCand()
    cand.candidate_id = "UNIT-ROAD-1"
    cand.sinuosity = 1.01
    cand.width_cv = 0.02
    cand.polyline_utm = LineString([(0, 0), (10000, 0)])
    ctx = make_gate_context(
        osm_lines_utm=[LineString([(0, 20), (10000, 20)])],  # parallel road 20 m away
        osm_buffer_m=100.0, osm_overlap_reject=0.15,
        straight_sinuosity=1.04, straight_width_cv=0.12,
    )
    ok, rec = gate1_infrastructure(cand, ctx)
    assert ok is False and rec["code"] == "ANTHROPOGENIC_INFRASTRUCTURE"


def test_gate3_unit_high_ndvi_rejects():
    cand = _FakeCand()
    cand.candidate_id = "UNIT-VEG-1"
    cand.skel_rows = np.array([50, 51, 52])
    cand.skel_cols = np.array([100, 101, 102])
    ctx = make_gate_context(
        ndvi=np.full((200, 200), 0.30), precip_7d_mm=0.1,
        max_ndvi=0.14, max_precip_7d_mm=2.0,
    )
    ok, rec = gate3_moisture(cand, ctx)
    assert ok is False and rec["code"] == "SURFACE_VEGETATION_OR_MOISTURE"


def test_gate4_unit_swath_seam_flagged():
    rng = np.random.default_rng(5)
    s_db = rng.normal(-19.0, 0.3, size=(256, 256))
    s_db[:, 128:] += 3.0  # synthetic swath seam
    ctx = make_gate_context(s_hh_db=s_db, ndvi=np.zeros((256, 256)))
    cand = _FakeCand()
    cand.candidate_id = "UNIT-SEAM-1"
    cand.skel_px = (np.array([100]), np.array([100]))
    ok, rec = gate4_multimodal_review(cand, ctx, chip_dir=None)
    assert ok is False and rec["code"] == "SENSOR_SWATH_SEAM"


# ------------------------------------------------- Monte Carlo truth tests
def test_monte_carlo_rejects_pure_noise_candidate():
    rng = np.random.default_rng(6)
    field = rng.normal(0.0, 0.4, size=(300, 300))
    mask = np.zeros((300, 300), bool)
    yy, xx = np.mgrid[0:300, 0:300]
    mask[((yy - 150) ** 2 / 900 + (xx - 150) ** 2 / 100) < 1.0] = True
    res = monte_carlo_spatial_test(field, mask, n=300, seed=6)
    assert res["p_value"] > 0.05  # noise cannot reach p < 0.001


def test_monte_carlo_accepts_strong_injection():
    rng = np.random.default_rng(7)
    field = rng.normal(0.0, 0.4, size=(300, 300))
    mask = np.zeros((300, 300), bool)
    yy, xx = np.mgrid[0:300, 0:300]
    mask[((yy - 150) ** 2 / 900 + (xx - 150) ** 2 / 100) < 1.0] = True
    field[mask] += 10.0
    res = monte_carlo_spatial_test(field, mask, n=1000, seed=7)
    assert res["p_value"] < 0.001


def test_temporal_persistence_fails_for_transient_noise():
    rng = np.random.default_rng(8)
    skel1 = np.zeros((200, 200), bool)
    skel1[50, 20:180] = True
    skel2 = np.zeros((200, 200), bool)
    skel2[150, 20:180] = True  # detection jumped 100 px in cycle 2
    res = temporal_persistence(skel1, skel2, delta_d2=lin_to_db(
        np.ones((200, 200)) * 10 ** (-18 / 10)), skel_px=(np.array([50] * 160),
        np.arange(20, 180)), min_overlap=0.6, min_contrast_db=4.0)
    assert res["pass"] is False


def test_temporal_persistence_passes_stationary_feature():
    skel1 = np.zeros((200, 200), bool)
    skel1[50, 20:180] = True
    skel2 = skel1.copy()
    skel2[52, 20:180] = True  # 2-px jitter between 12-day cycles
    delta2 = np.full((200, 200), 8.5)
    res = temporal_persistence(skel1, skel2, delta_d2=delta2,
                               skel_px=(np.array([50] * 160), np.arange(20, 180)),
                               min_overlap=0.6, min_contrast_db=4.0)
    assert res["pass"] is True
