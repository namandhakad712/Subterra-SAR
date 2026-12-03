"""Round-12 tests -- 1-D normal-profile prominence (R12 core gate).

Round 11's shoulder gate demanded EQUAL banks and lost 2 of the 4 Wadi Howar
segments.  The prominence gate asks whether the centerline is a local extremum
that beats BOTH shoulders, which tolerates asymmetric banks and still rejects a
monotonic step edge whose center sits between the two shoulders.
"""
from __future__ import annotations

import numpy as np
import pytest

from subterra_sar.discovery.symmetry import normal_profile_prominence_db

PIX = 20.0


def _trunk_v(row0=20, row1=300, col=160):
    """Vertical trunk: the normal is horizontal, so a VERTICAL band is a ridge."""
    return np.column_stack([np.linspace(row0, row1, 160), np.full(160, float(col))])


# --------------------------------------------------------------- band cases
def test_symmetric_trough_passes():
    field = np.zeros((320, 320))
    field[:, 155:165] = -6.0                 # vertical dark fill, banks at 0
    res = normal_profile_prominence_db(field, _trunk_v(), pixel_m=PIX,
                                       offset_m=160.0, station_m=50.0)
    assert res["n_stations"] >= 8
    assert res["median_prominence_db"] >= 2.5
    assert res["polarity"] == "DARK_RR1"
    assert res["extrema_fraction"] > 0.9


def test_asymmetric_banks_still_pass():
    # left bank at +2 dB, right bank at -1 dB: the old asym gate would reject
    field = np.zeros((320, 320))
    field[:, :155] += 2.0                    # left bank brighter
    field[:, 155:165] += 9.0                 # bright ridge centre
    field[:, 165:] += -1.0                   # right bank lower
    res = normal_profile_prominence_db(field, _trunk_v(), pixel_m=PIX,
                                       offset_m=160.0, station_m=50.0)
    assert res["median_prominence_db"] >= 2.5
    assert res["polarity"] == "BRIGHT_RR2"
    assert abs(res["left_db"] - res["right_db"]) > 2.0   # banks differ


def test_bright_ridge_center_beats_both_shoulders():
    field = np.zeros((320, 320))
    field[:, 155:165] = 5.0
    res = normal_profile_prominence_db(field, _trunk_v(), pixel_m=PIX)
    assert res["median_prominence_db"] >= 2.5
    assert res["polarity"] == "BRIGHT_RR2"


# ------------------------------------------------------------ step-edge case
def test_monotonic_step_edge_is_rejected():
    """The round-10 artefact: the center sits ON the step, level with one bank."""
    field = np.zeros((320, 320))
    field[:, :160] = 6.0                     # plateau west of the trunk
    res = normal_profile_prominence_db(field, _trunk_v(col=160), pixel_m=PIX,
                                       offset_m=160.0, station_m=50.0)
    assert res["median_prominence_db"] < 2.5
    assert res["extrema_fraction"] < 0.5     # one shoulder is level with center


def test_step_edge_with_centre_on_the_slope_is_rejected():
    # the analytic step edge: center halfway up the ramp, banks on both sides
    field = np.zeros((320, 320))
    ramp = np.clip(np.linspace(-1.0, 1.5, 320), 0.0, None)  # 0 -> ~4.5 dB over 60 px
    field[:] = ramp[None, :]
    res = normal_profile_prominence_db(field, _trunk_v(col=160), pixel_m=PIX,
                                       offset_m=160.0, station_m=50.0)
    assert res["median_prominence_db"] < 2.5


def test_linear_ramp_is_rejected():
    field = np.zeros((320, 320))
    field[:] = np.linspace(0.0, 10.0, 320)[None, :]
    res = normal_profile_prominence_db(field, _trunk_v(), pixel_m=PIX)
    assert res["median_prominence_db"] < 2.5


def test_tiny_contrast_is_rejected():
    field = np.zeros((320, 320))
    field[:, 155:165] = 1.0                  # below the 2.5 dB threshold
    res = normal_profile_prominence_db(field, _trunk_v(), pixel_m=PIX)
    assert res["median_prominence_db"] < 2.5


# ------------------------------------------------------------------ guards
def test_no_data_returns_nan_not_a_pass():
    res = normal_profile_prominence_db(np.full((100, 100), np.nan),
                                       _trunk_v(row0=10, row1=90))
    assert np.isnan(res["median_prominence_db"])
    assert res["n_stations"] == 0


def test_short_trunk_returns_nan():
    pts = np.array([[50.0, 10.0], [50.0, 12.0], [50.0, 14.0]])
    res = normal_profile_prominence_db(np.zeros((100, 100)), pts,
                                       station_m=50.0, min_stations=8)
    assert np.isnan(res["median_prominence_db"])


@pytest.mark.parametrize("offset_m,station_m", [(160.0, 50.0), (200.0, 100.0)])
def test_sampling_geometry_is_recorded(offset_m, station_m):
    field = np.zeros((400, 400))
    field[:, 195:205] = 6.0
    res = normal_profile_prominence_db(field, _trunk_v(row0=20, row1=380,
                                                       col=200),
                                       pixel_m=PIX, offset_m=offset_m,
                                       station_m=station_m)
    assert res["offset_m"] == offset_m
    assert res["station_m"] == station_m
    assert res["n_stations"] >= 8
