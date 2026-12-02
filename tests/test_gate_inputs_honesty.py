"""Round-10c tests -- falsification gates must declare incomplete inputs.

Fail-open history: Gate 3 substituted 0.0 mm for a MISSING precipitation
product, so a candidate "passed moisture" with no moisture data at all. The
gates now record exactly which inputs existed (INCOMPLETE_INPUTS) while still
never crashing the chain.
"""
from types import SimpleNamespace

import numpy as np

from subterra_sar.discovery.adversarial_falsifier import (
    gate2_topography,
    gate3_moisture,
    make_gate_context,
)

SHAPE = (40, 40)


def _cand():
    rr = np.arange(5, 25)
    cc = (np.arange(5, 25) * 0.5 + 5).astype(int)
    return SimpleNamespace(candidate_id="T-C1", skel_rows=rr, skel_cols=cc,
                           azimuth_deg=45.0, sinuosity=1.3, width_cv=0.4,
                           mask=np.zeros(SHAPE, bool))


def test_gate3_flags_missing_precip_instead_of_treating_it_as_dry():
    ctx = make_gate_context(ndvi=np.full(SHAPE, 0.05), precip_7d_mm=None,
                            max_ndvi=0.18, max_precip_7d_mm=2.0)
    ok, rec = gate3_moisture(_cand(), ctx)
    assert ok is True                      # no data must not fake a rejection
    assert rec["metrics"]["status"] == "INCOMPLETE_INPUTS"
    assert rec["metrics"]["inputs"] == {"ndvi": True, "precip_7d_mm": False}
    assert rec["metrics"]["precip_7d_mm"] is None


def test_gate3_complete_inputs_have_no_status_flag():
    ctx = make_gate_context(ndvi=np.full(SHAPE, 0.05), precip_7d_mm=0.3,
                            max_ndvi=0.18, max_precip_7d_mm=2.0)
    ok, rec = gate3_moisture(_cand(), ctx)
    assert ok is True
    assert "status" not in rec["metrics"]


def test_gate3_still_rejects_wet_or_green_surfaces():
    wet = make_gate_context(ndvi=np.full(SHAPE, 0.05), precip_7d_mm=9.0)
    ok, rec = gate3_moisture(_cand(), wet)
    assert ok is False and rec["code"] == "SURFACE_VEGETATION_OR_MOISTURE"
    green = make_gate_context(ndvi=np.full(SHAPE, 0.4), precip_7d_mm=0.0,
                              max_ndvi=0.18)
    ok, rec = gate3_moisture(_cand(), green)
    assert ok is False


def test_gate2_flags_missing_dem_slope():
    ctx = make_gate_context(slope_deg=None)
    ok, rec = gate2_topography(_cand(), ctx)
    assert ok is True
    assert rec["metrics"]["status"] == "INCOMPLETE_INPUTS"
    assert rec["metrics"]["inputs"]["slope_deg"] is False


def test_gate1_flags_missing_osm_vectors():
    """An Overpass outage must not look like a clean infrastructure pass."""
    from subterra_sar.discovery.adversarial_falsifier import gate1_infrastructure
    ctx = make_gate_context(osm_lines_utm=[])
    ok, rec = gate1_infrastructure(_cand(), ctx)
    assert ok is True
    assert rec["metrics"]["status"] == "INCOMPLETE_INPUTS"
    assert rec["metrics"]["inputs"]["osm_lines"] == 0
