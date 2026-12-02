"""Round-10b tests -- dual-band temporal tool must not fail open.

A missing product-mode token previously produced gate_status "SAME_MODE",
which would have let a cross-mode comparison masquerade as the round-9
temporal gate. Unknown mode must be treated as UNKNOWN/exploratory.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from ls_dualband_temporal import (  # noqa: E402
    _acq, _granule, _s_granule, gate_status, mode_of,
)

FLAT = {"l_granule": "NISAR_L2_PR_GCOV_034_164_D_075_2005_QPDH_A_2026",
        "l_utc": "2026-11-04T14:05:21Z", "epsg": 32642}
NESTED = {"l_band": {"granule_id": "NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_2026",
                     "acquisition_utc": "2026-10-23T14:05:21Z"},
          "s_band": {"granule_id": "NISAR_S2_PR_GCOV_033_164_D_075_3700_CRNA_A_2026"}}


def test_mode_tokens():
    assert mode_of("..._QPDH_...") == "QPDH"
    assert mode_of("..._DHDH_...") == "DHDH"
    assert mode_of("nope") is None


def test_records_are_read_in_both_shapes():
    assert "QPDH" in _granule(FLAT)
    assert "DHDH" in _granule(NESTED)
    assert "CRNA" in _s_granule(NESTED)
    assert _acq(FLAT).startswith("2026-11-04")
    assert _acq(NESTED).startswith("2026-10-23")


def test_gate_status_is_fail_safe():
    s, cross = gate_status("QPDH", "QPDH")
    assert "SAME_MODE" in s and cross is False
    s, cross = gate_status("QPDH", "DHDH")
    assert "CROSS_MODE_EXPLORATORY" in s and cross is True
    s, cross = gate_status("QPDH", None)
    assert "UNKNOWN_L_MODE" in s and cross is False
    s, cross = gate_status(None, None)
    assert "UNKNOWN_L_MODE" in s
