"""Round-11 tests -- R10M18 confound guards (high-pass, shoulders, barbs, pans).

Every test builds its own synthetic field so the expected verdict is known
beforehand: a ramp must vanish, a channel must keep its contrast, a step edge
must fail the shoulder test, a barb must be pruned, a pan must be rejected.
"""
from __future__ import annotations

import numpy as np
import pytest

from subterra_sar.discovery.symmetry import (
    aspect_ratio,
    is_closed_depression,
    mesoscale_highpass,
    prune_barbs,
    shoulder_asymmetry_db,
)

PIX = 20.0  # metres per pixel (the mission grid)


# --------------------------------------------------------------- high-pass
def test_highpass_keeps_narrow_channel_and_kills_ramp():
    H, W = 200, 200
    cols = np.arange(W)[None, :].repeat(H, axis=0).astype(float)
    ramp = 0.02 * cols                     # 4 dB across the 200 px window
    channel = np.zeros((H, W))
    channel[:, 98:102] = 6.0               # 80 m wide, +6 dB
    field = ramp + channel

    hp, bg = mesoscale_highpass(field, sigma_px=40.0)

    # the ramp is background: residual far from the channel collapses to a
    # small fraction of the 3.2 dB that the ramp spans over half the window
    ramp_half_span_db = 0.02 * 100.0
    assert abs(np.nanmedian(hp[:, 40:60])) < 0.15 * ramp_half_span_db
    assert abs(np.nanmedian(hp[:, 150:180])) < 0.15 * ramp_half_span_db
    # the channel survives nearly intact
    assert abs(np.nanmedian(hp[:, 99:101]) - 6.0) < 0.6
    # the background tracks the ramp
    assert bg[0, 150] > bg[0, 50]


def test_highpass_is_nan_aware():
    field = np.full((60, 60), 5.0)
    field[:20, :20] = np.nan               # no-data corner
    hp, bg = mesoscale_highpass(field, sigma_px=10.0)
    assert np.isnan(hp[:20, :20]).all()
    # a no-data corner must not bias the background of valid pixels to 0 dB
    assert abs(np.nanmedian(hp[30:, 30:])) < 1e-6
    assert abs(np.nanmedian(bg[30:, 30:]) - 5.0) < 1e-6


def test_highpass_on_all_nan_returns_nan():
    hp, bg = mesoscale_highpass(np.full((10, 10), np.nan), sigma_px=4.0)
    assert np.isnan(hp).all() and np.isnan(bg).all()


# --------------------------------------------------------------- shoulders
def _trunk(n=120, row0=100):
    """Vertical trunk: normal is horizontal (row constant, col varies)."""
    return np.column_stack([np.full(n, float(row0)),
                            np.linspace(20, 180, n)])


def test_symmetric_trough_has_small_asymmetry():
    field = np.zeros((200, 200))
    field[:, 95:105] = -5.0                # trough
    res = shoulder_asymmetry_db(field, _trunk(), pixel_m=PIX, offset_m=160.0)
    assert res["n_samples"] >= 4
    assert res["asym_db"] < 0.5


def test_step_edge_has_large_asymmetry():
    # the trunk runs along the step, so its two normals fall on opposite sides
    field = np.zeros((200, 200))
    field[:50, :] = 4.0                    # bright plateau on one side only
    res = shoulder_asymmetry_db(field, _trunk(row0=50), pixel_m=PIX,
                                offset_m=160.0)
    assert res["n_samples"] >= 4
    assert res["asym_db"] > 2.0            # guard threshold


def test_shoulder_is_unknown_when_field_has_no_data():
    res = shoulder_asymmetry_db(np.full((50, 50), np.nan), _trunk(n=10),
                                pixel_m=PIX)
    assert np.isnan(res["asym_db"])
    assert res["n_samples"] == 0


def test_shoulder_needs_three_points():
    res = shoulder_asymmetry_db(np.zeros((50, 50)),
                                np.array([[10.0, 10.0], [10.0, 20.0]]),
                                pixel_m=PIX)
    assert np.isnan(res["asym_db"])


# ------------------------------------------------------------------- barbs
def test_prune_barbs_removes_short_spurs_only():
    skel = np.zeros((60, 60), bool)
    skel[30, 5:55] = True                  # main trunk
    skel[28:30, 20] = True                 # 2 px barb  (~40 m)
    skel[30:37, 34] = True                 # 7 px branch (~140 m)
    pruned, n_removed = prune_barbs(skel, PIX, min_len_m=200.0)
    assert n_removed >= 2
    assert not pruned[28:30, 20].any()     # short barb gone
    assert pruned[30, 5:55].sum() >= 50    # trunk intact
    # a 140 m spur is also shorter than 200 m and is pruned
    assert not pruned[31:37, 34].any()


def test_prune_barbs_keeps_long_spur():
    skel = np.zeros((80, 80), bool)
    skel[40, 5:75] = True
    skel[40:60, 40] = True                 # 20 px = 400 m >= 200 m
    pruned, _ = prune_barbs(skel, PIX, min_len_m=200.0)
    assert pruned[40:60, 40].sum() >= 15


def test_prune_barbs_no_endpoints_is_identity():
    skel = np.zeros((30, 30), bool)
    skel[5:25, 5:25] = True                # a filled block: no endpoints
    pruned, removed = prune_barbs(skel, PIX)
    assert removed == 0
    assert np.array_equal(pruned, skel)


# ------------------------------------------------------------------- pans
def test_aspect_ratio_and_depression_verdict():
    assert aspect_ratio(2100.0, 500.0) == pytest.approx(4.2)
    assert not is_closed_depression(2100.0, 500.0)      # a reach
    assert is_closed_depression(1200.0, 1200.0)         # round pan
    assert is_closed_depression(900.0, 400.0)           # oval pan (2.25)
    assert is_closed_depression(1000.0, 400.0, min_aspect=2.0) is False


def test_zero_width_is_handled_without_dividing_by_zero():
    # a zero-width footprint has no closed boundary: it is not a pan, and the
    # epsilon must keep the ratio finite instead of raising
    ar = aspect_ratio(1000.0, 0.0)
    assert np.isfinite(ar) and ar > 1e6
    assert is_closed_depression(1000.0, 0.0) is False
