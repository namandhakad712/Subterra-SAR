"""Round-10 tests -- dual-band burial-depth inversion (Priority 2)."""
import numpy as np
import pytest

from subterra_sar.physics.depth import (
    SKIN_DEPTH_L_M,
    delta_sigma_sub,
    interpret_depth,
    invert_depth_m,
    invert_feature,
    sample_at_pixels,
    span_2col,
)


def test_interpretation_flags_sub_band_differential():
    # the Kutch round-10 case: 1.0 dB median, in-band fraction 4% -> the
    # differential is NOT penetration-consistent, so 0.19 m is not a depth
    assert interpret_depth(0.19, 0.04) == \
        "DIFFERENTIAL_OUTSIDE_PENETRATION_BAND"
    # a 7 dB differential, mostly in-band, ~1.3 m -> plausible burial
    assert interpret_depth(1.28, 0.8) == "CONSISTENT_WITH_BURIAL"
    # in-band but deeper than the ~1.6 m practical floor -> upper bound only
    assert interpret_depth(3.4, 0.9) == "ABOVE_MODEL_RANGE_UPPER_BOUND_ONLY"
    # in-band, shallow but below the practical floor is still flagged
    assert interpret_depth(0.5, 0.9) == "BELOW_PRACTICAL_IMAGING_DEPTH"
    assert interpret_depth(None, None) == "NO_ESTIMATE"


def test_depth_formula_matches_blueprint():
    # 6.95 dB * 3.18 / 17.37 = 1.272 m
    assert invert_depth_m(6.95) == pytest.approx(6.95 * SKIN_DEPTH_L_M / 17.37)
    assert invert_depth_m(-6.95) == pytest.approx(invert_depth_m(6.95))
    assert np.isnan(invert_depth_m(np.nan))


def test_span_dual_pol():
    hh = np.array([[0.01, 0.02]])
    hv = np.array([[0.001, 0.002]])
    assert np.allclose(span_2col(hh, hv), hh + 2 * hv)


def test_delta_recovers_known_contrast_after_offset():
    # L = 10x S everywhere -> 10 dB, removed by the scene-median offset;
    # one bright patch gains +6 dB relative to the background.
    l = np.full((20, 20), 10.0)
    s = np.full((20, 20), 1.0)
    l[8:12, 8:12] = 10.0 * 10 ** (6.0 / 10.0)
    d, off = delta_sigma_sub(l, s)
    # the offset absorbs the 10 dB basis difference; the residual is the
    # +6 dB patch on a 0 dB background
    assert off == pytest.approx(10.0, abs=0.15)
    assert d[10, 10] == pytest.approx(6.0, abs=0.2)
    assert d[0, 0] == pytest.approx(0.0, abs=0.2)


def test_dimmest_tercile_background_is_used_when_requested():
    l = np.ones((10, 10))
    s = np.ones((10, 10))
    l[:3, :] = 10.0                       # bright 30% of the scene
    d, off = delta_sigma_sub(l, s, background="dimmest", sand_percentile=50)
    # dimmest half is the 0 dB sand -> offset 0, the bright block keeps +10 dB
    assert off == pytest.approx(0.0, abs=0.05)
    assert d[0, 0] == pytest.approx(10.0, abs=0.05)


def test_feature_depth_uses_median_and_reports_band_fraction():
    field = np.zeros((30, 30))
    rows = np.array([10, 10, 10, 10])
    cols = np.array([10, 11, 12, 13])
    field[10, 10:14] = [7.0, 7.2, 20.0, 0.5]   # one dihedral spike, one flat px
    out = invert_feature(field, rows, cols)
    assert out["status"] == "OK"
    assert out["median_abs_delta_db"] == pytest.approx(7.1, abs=0.01)
    assert out["depth_m"] == pytest.approx(round(7.1 * 3.18 / 17.37, 2))
    assert out["in_band_fraction"] == pytest.approx(0.5)   # 2 of 4 in band
    assert out["physics"]["two_way_db"] == 17.37


def test_no_samples_is_explicit_not_fabricated():
    field = np.full((5, 5), np.nan)
    out = invert_feature(field, np.array([1]), np.array([1]))
    assert out["status"] == "NO_FINITE_SAMPLES"
    assert out["depth_m"] is None


def test_sampling_is_bounds_safe():
    field = np.arange(9).reshape(3, 3)
    vals = sample_at_pixels(field, np.array([-2, 99]), np.array([0, 99]))
    assert vals.tolist() == [0, 8]
