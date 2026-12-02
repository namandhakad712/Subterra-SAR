"""Round-10b tests -- dual-band cross-date geometric persistence."""
import numpy as np

from subterra_sar.audit.temporal_geometry import (
    compare_candidates,
    distance_to_polylines,
    persistence,
    sample_polyline,
    verdict,
)

# ~0.001 deg of longitude at 27 N is ~99 m; a small local grid is enough.
LINE = [[70.200, 27.200], [70.200, 27.210]]          # N-S, ~1.1 km
SHIFTED = [[70.2010, 27.200], [70.2010, 27.210]]     # ~100 m east
FAR = [[70.220, 27.200], [70.220, 27.210]]           # ~2 km east


def test_sampling_spacing_and_endpoints():
    xy = np.array([[0.0, 0.0], [1000.0, 0.0]])
    pts = sample_polyline(xy, spacing_m=100.0)
    assert len(pts) == 11
    assert pts[0].tolist() == [0.0, 0.0]
    assert pts[-1].tolist() == [1000.0, 0.0]


def test_identical_polyline_is_fully_persistent():
    r = persistence(LINE, [LINE], tol_m=50.0)
    assert r["status"] == "OK"
    assert r["overlap"] == 1.0
    assert r["median_distance_m"] < 1.0
    assert verdict(r["overlap"]) == "SPATIALLY_REPRODUCED"


def test_tolerance_boundary_is_honest():
    near = persistence(LINE, [SHIFTED], tol_m=50.0)
    wide = persistence(LINE, [SHIFTED], tol_m=150.0)
    assert near["overlap"] < 0.1            # ~100 m shift vs 50 m tolerance
    assert wide["overlap"] == 1.0


def test_disjoint_polyline_is_not_reproduced():
    r = persistence(LINE, [FAR], tol_m=100.0)
    assert r["overlap"] == 0.0
    assert verdict(r["overlap"]) == "NOT_REPRODUCED"


def test_no_second_date_candidates_is_explicit():
    r = persistence(LINE, [])
    assert r["status"] == "NO_SECOND_DATE_CANDIDATES"
    assert r["overlap"] == 0.0
    assert verdict(None) == "NO_MEASURE"


def test_partial_band():
    assert verdict(0.45) == "PARTIALLY_REPRODUCED"
    assert verdict(0.6) == "SPATIALLY_REPRODUCED"
    assert verdict(0.29) == "NOT_REPRODUCED"


def test_distance_to_empty_reference_is_infinite():
    d = distance_to_polylines(np.array([[0.0, 0.0]]), [])
    assert np.isinf(d).all()


def test_compare_candidates_aggregates_and_verdicts():
    a = [{"candidate_id": "A1", "length_km": 3.0, "sinuosity": 1.2,
          "geometry_lonlat": LINE},
         {"candidate_id": "A2", "length_km": 2.0, "sinuosity": 1.3,
          "geometry_lonlat": FAR}]
    b = [{"candidate_id": "B1", "length_km": 3.0, "sinuosity": 1.2,
          "geometry_lonlat": LINE}]
    out = compare_candidates(a, b, tols=(100.0, 250.0))
    s = out["summary"]
    assert s["n_a"] == 2 and s["n_b"] == 1
    assert s["n_reproduced_a_to_b"] == 1
    assert out["a_to_b"][0]["verdict"] == "SPATIALLY_REPRODUCED"
    assert out["a_to_b"][1]["verdict"] == "NOT_REPRODUCED"
    assert set(out["a_to_b"][0]["by_tolerance"]) == {"tol_100m", "tol_250m"}
    assert s["n_reproduced_b_to_a"] == 1
