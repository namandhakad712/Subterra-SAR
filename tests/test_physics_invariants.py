"""Physics invariant tests (master blueprint Section 5 checklist).

Written BEFORE implementation (TDD). All tests run on synthetic radar
tensors; no network, no flight data, no fabrication.
"""
import numpy as np
import pytest

from subterra_sar.physics.radiometry import db_to_lin, lin_to_db, robust_zscore
from subterra_sar.physics.speckle import refined_lee
from subterra_sar.physics.decomposition import (
    LAMBDA_M,
    anomaly_score,
    depolarization_index,
    delta_sigma_sub_db,
    idealized_burial_depth_m,
    skin_depth,
    subsurface_decomposition,
)
from subterra_sar.sim.synthetic_scene import make_channel_only_scene
from subterra_sar.discovery.topology_miner import run_detection


# ---------------------------------------------------------------- skin depth
def test_skin_depth_matches_blueprint_values():
    # Blueprint 2.1: delta_p(S) ~ 1.24 m, delta_p(L) ~ 3.18 m (eps'' = 0.012)
    assert skin_depth(LAMBDA_M["S"]) == pytest.approx(1.24, rel=0.01)
    assert skin_depth(LAMBDA_M["L"]) == pytest.approx(3.18, rel=0.01)


def test_skin_depth_monotonic_in_wavelength():
    assert skin_depth(LAMBDA_M["L"]) > skin_depth(LAMBDA_M["S"])


# ---------------------------------------------------------------- radiometry
def test_linear_db_roundtrip():
    rng = np.random.default_rng(0)
    x = 10 ** (rng.uniform(-25, -5, 1000) / 10.0)
    assert np.allclose(db_to_lin(lin_to_db(x)), x, rtol=1e-9)


def test_robust_zscore_properties():
    rng = np.random.default_rng(1)
    x = rng.normal(0.0, 1.0, 100_000)
    z = robust_zscore(x)
    assert np.median(z) == pytest.approx(0.0, abs=1e-3)  # median maps to 0
    assert np.std(z) == pytest.approx(1.0, abs=0.05)     # MAD-consistent scale
    # Robust to outliers: 1% extreme contamination must not blow up the scale
    x2 = x.copy()
    x2[::100] = 1e6
    z2 = robust_zscore(x2)
    assert np.median(np.abs(z2)) < 5.0


# ------------------------------------------------------------- Refined Lee
def _speckle_image(rng, mean_lin, shape=(256, 256), enl=16.0):
    return mean_lin * rng.gamma(enl, 1.0 / enl, size=shape)


def test_refined_lee_preserves_mean_radiometric_power():
    # Blueprint: filtered mean within +/- 2% of input mean.
    rng = np.random.default_rng(2)
    img = _speckle_image(rng, 10 ** (-18.0 / 10.0))
    out = refined_lee(img, window=5, enl=16.0)
    assert abs(out.mean() / img.mean() - 1.0) <= 0.02


def test_refined_lee_suppresses_speckle_in_homogeneous_region():
    rng = np.random.default_rng(3)
    img = _speckle_image(rng, 10 ** (-18.0 / 10.0))
    out = refined_lee(img, window=5, enl=16.0)
    c = tuple(slice(64, 192) for _ in range(2))
    assert np.std(out[c]) <= 0.6 * np.std(img[c])


def test_refined_lee_preserves_edges():
    # Vertical radiometric step: transition must stay sharp (edge-aligned spans).
    rng = np.random.default_rng(4)
    mu1, mu2 = 10 ** (-18.0 / 10.0), 10 ** (-8.0 / 10.0)
    img = np.empty((128, 256))
    img[:, :128] = _speckle_image(rng, mu1, shape=(128, 128))
    img[:, 128:] = _speckle_image(rng, mu2, shape=(128, 128))
    out = refined_lee(img, window=5, enl=16.0)
    col = out.mean(axis=0)
    lo, hi = mu1, mu2
    band = (col > lo + 0.2 * (hi - lo)) & (col < lo + 0.8 * (hi - lo))
    rl_width = int(band.sum())
    # A plain 5x5 boxcar smears the edge across ~5 columns; Refined Lee <= 3.
    assert rl_width <= 3
    # and the step magnitude itself is preserved (no edge dilution)
    assert col[120] == pytest.approx(mu1, rel=0.25)
    assert col[136] == pytest.approx(mu2, rel=0.25)


# ---------------------------------------------------- polarimetric indices
def test_delta_sigma_sub_and_anomaly_score_isolate_channel():
    scene = make_channel_only_scene(shape=(512, 512), seed=11)
    delta = delta_sigma_sub_db(scene["l_hh_filt"], scene["s_hh_filt"])
    d_vol = depolarization_index(scene["l_hv_filt"], scene["l_hh_filt"],
                                 scene["l_vv_filt"])
    s_anom = anomaly_score(delta, scene["s_hh_filt"], d_vol)
    ch, bg = scene["channel_mask"], scene["background_mask"]
    # Injected contrast is +7 dB (round-9 physical band 3.5-9.5 dB);
    # recovered mean must be close
    assert delta[ch].mean() == pytest.approx(7.0, abs=1.0)
    assert delta[bg].mean() == pytest.approx(0.0, abs=0.5)
    assert s_anom[ch].mean() > 20.0          # strong positive anomaly
    assert np.median(s_anom[bg]) < 1.0       # background stays near zero


def test_depolarization_index_separates_rough_from_specular():
    mu = 10 ** (-17.0 / 10.0)
    rough = depolarization_index(mu * 8.0, mu, mu)       # high cross-pol bed
    specular = depolarization_index(mu / 20.0, mu, mu)   # flat bedrock
    assert rough > 0.15
    assert specular < 0.03


def test_idealized_burial_depth_consistent_with_contrast():
    # Two-way homogeneous-sand attenuation model: d = dB * delta_p / 17.37
    d = idealized_burial_depth_m(delta_db=10.0, skin_depth_m=skin_depth(LAMBDA_M["L"]))
    assert d == pytest.approx(1.83, abs=0.05)


# --------------------------------------- end-to-end recovery of an injection
def test_synthetic_channel_injection_recovered_iou_gt_90pct():
    """Blueprint checklist: injected buried channel recovered at > 90% IoU.

    Path-IoU definition: the detected skeleton and the ground-truth channel
    centerline are BOTH buffered by the same disk radius (the detected
    half-width estimate rounded up, +1 px registration tolerance), so the
    metric measures geometric recovery of the injected channel without a
    width-estimation confound.
    """
    from scipy.ndimage import binary_dilation
    from skimage.morphology import disk

    scene = make_channel_only_scene(shape=(512, 512), seed=11)
    delta = delta_sigma_sub_db(scene["l_hh_filt"], scene["s_hh_filt"])
    d_vol = depolarization_index(scene["l_hv_filt"], scene["l_hh_filt"],
                                 scene["l_vv_filt"])
    s_anom = anomaly_score(delta, scene["s_hh_filt"], d_vol)
    result = run_detection(s_anom, delta, d_vol, pixel_size_m=20.0)
    cands = result["candidates"]
    assert len(cands) >= 1
    best = max(cands, key=lambda c: c.length_km)
    assert best.length_km >= 2.0
    assert 1.15 <= best.sinuosity <= 2.80
    assert best.mean_delta_db >= 4.0
    radius = result["skeleton_buffer_radius"][best.component_id]
    det = result["skeleton_buffered"][best.component_id]
    truth = binary_dilation(scene["channel_centerline"], structure=disk(radius))
    iou = np.logical_and(det, truth).sum() / np.logical_or(det, truth).sum()
    assert iou > 0.90, f"IoU={iou:.3f}"


# ------------------------------------------- dual-pol (DHDH) invariants
# Real NISAR Thar granules are DHDH (HH/HV only, no VVVV); see
# docs/literature_review.md row 10 and state/run_manifest.json granule IDs.
def test_dual_pol_dvol_is_bounded_crosspol_fraction():
    """DHDH proxy D_vol = 2*HV / (HH + 2*HV) is the cross-pol fraction of
    the observable dual-pol Span (reciprocity VH == HV), hence in [0, 1]."""
    rng = np.random.default_rng(3)
    hh = 10 ** (-16 / 10.0) * rng.gamma(16.0, 1 / 16.0, size=(64, 64))
    hv = hh * rng.uniform(0.01, 0.9, size=(64, 64))
    d = depolarization_index(hv, hh, None)
    assert np.all(d >= 0.0) and np.all(d <= 1.0)
    # no cross-pol -> no depolarization
    assert np.allclose(depolarization_index(np.zeros_like(hh), hh, None), 0.0)


def test_dual_pol_decomposition_labels_mode_and_stays_finite():
    """Full Agent-2 chain must run on HH/HV-only tensors, record
    pol_mode='dual' for provenance, and keep every index finite."""
    rng = np.random.default_rng(4)
    n = 96
    l_hh = 10 ** (-15 / 10.0) * rng.gamma(16.0, 1 / 16.0, size=(n, n))
    l_hv = l_hh * 0.12
    s_hh = 10 ** (-17.8 / 10.0) * rng.gamma(16.0, 1 / 16.0, size=(n, n))
    out = subsurface_decomposition(l_hh, l_hv, None, s_hh)
    assert out["pol_mode"] == "dual"
    assert out["l_filt"]["VV"] is None
    for key in ("delta_sigma_sub_db", "d_vol", "s_anom"):
        assert np.all(np.isfinite(out[key]))
    assert out["s_anom"].shape == (n, n)


def test_quad_pol_definition_unchanged_by_dual_pol_support():
    """Backward compatibility: with VV present the blueprint definition
    D_vol = HV / (HH + VV) and pol_mode='quad' are preserved exactly."""
    rng = np.random.default_rng(5)
    n = 64
    l_hh = 10 ** (-15 / 10.0) * rng.gamma(16.0, 1 / 16.0, size=(n, n))
    l_hv = l_hh * 0.12
    l_vv = l_hh * 1.05
    s_hh = 10 ** (-17.8 / 10.0) * rng.gamma(16.0, 1 / 16.0, size=(n, n))
    d = depolarization_index(l_hv, l_hh, l_vv)
    assert np.allclose(d, l_hv / (l_hh + l_vv))
    out = subsurface_decomposition(l_hh, l_hv, l_vv, s_hh)
    assert out["pol_mode"] == "quad"
    assert out["l_filt"]["VV"] is not None
