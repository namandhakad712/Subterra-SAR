"""Course-informed subwindow placement (round 6).

Kar (2020, PINSA 86:405) maps the buried Saraswati paleo-valley through
Anupgarh -> Khajuwala -> Tanot -> Shahgarh -> Umarkot; the Tanot-Shahgarh
reach passes ~25-45 km WEST of the previous AOI-centre subwindow
(70.75E, 27.0N). Targets may now carry an explicit `subwindow_center:
[lon, lat]` placement; absent that, the AOI bbox centre is used exactly
as before.
"""
import pytest

from subterra_sar.orchestrator import _mission_center

THAR_CFG = {"id": "thar_jaisalmer_core",
            "bbox": [70.35, 26.65, 71.15, 27.35]}


def test_mission_center_defaults_to_aoi_center():
    lon, lat, source = _mission_center(THAR_CFG)
    assert (lon, lat) == (70.75, 27.0)
    assert source == "aoi_center"


def test_mission_center_honors_course_informed_subwindow():
    cfg = dict(THAR_CFG, subwindow_center=[70.30, 27.20])
    lon, lat, source = _mission_center(cfg)
    assert (lon, lat) == (70.30, 27.20)
    assert source == "config"


def test_mission_center_ignores_malformed_subwindow():
    cfg = dict(THAR_CFG, subwindow_center="nonsense")
    lon, lat, source = _mission_center(cfg)
    assert (lon, lat) == (70.75, 27.0)  # falls back to the AOI centre
    assert "ignored" in source


def test_mission_center_ignores_short_subwindow():
    cfg = dict(THAR_CFG, subwindow_center=[70.30])
    lon, lat, source = _mission_center(cfg)
    assert (lon, lat) == (70.75, 27.0)
    assert "ignored" in source
