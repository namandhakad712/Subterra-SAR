"""Gate 2.5 tests -- dune-crest azimuth alignment (interdune confounder).

Written BEFORE implementation (TDD). Design per docs/paleochannel_course.md
section 5 (round 6, Subagent 6-c; sources: Kar 2020; Ewing, Kocurek & Lake
2006 doi:10.1002/esp.1312; Scuderi 2019 doi:10.1016/j.aeolia.2019.04.001;
GST method after the structure-tensor formulation).

Proves on clearly-labelled SYNTHETIC (non-flight) dune geometry that:
  * the gradient structure tensor recovers a known crest azimuth,
  * axial statistics handle the 180 deg ambiguity and bimodal populations,
  * an interdune-parallel candidate is REJECTED, a transverse candidate
    PASSES, the soft band 10-25 deg is resolved by the crest-crossing
    discriminator, and a periodic interdune family is rejected,
  * low valid dune coverage ABSTAINS instead of rejecting,
  * gate 2.5 slots into the sequential chain between gates 2 and 3.
"""
import types

import numpy as np
import pytest
from shapely.geometry import LineString

from subterra_sar.discovery.dune_orientation import (
    DuneOrientationField,
    axial_diff_deg,
    axial_median_deg,
    axial_modes_deg,
    crest_crossing_fraction,
    crest_skeleton_lines,
    dominant_wavelength_m,
    gradient_structure_tensor,
    interdune_periodic,
    resample_stations,
    station_alignment_stats,
)
from subterra_sar.discovery.adversarial_falsifier import (
    gate25_dune_alignment,
    make_gate_context,
    run_four_gates,
)

PIXEL_M = 30.0
LAM = 600.0


# --------------------------------------------------------- synthetic harness
def synth_dune_dem(shape=(256, 256), pixel_m=PIXEL_M, crest_azimuth_deg=45.0,
                   wavelength_m=LAM, height_m=12.0, noise_m=0.24, seed=7):
    """Synthetic (non-flight) sinusoidal dune field.

    Crests run along `crest_azimuth_deg` (degrees clockwise from north).
    UTM-like coordinates: x east (columns), y north (rows decrease y).
    """
    rng = np.random.default_rng(seed)
    H, W = shape
    a = np.deg2rad(crest_azimuth_deg)
    xs = np.arange(W) * pixel_m
    ys = -np.arange(H) * pixel_m
    X, Y = np.meshgrid(xs, ys)
    # normal direction (perpendicular to crest line): azimuth A+90
    n1, n2 = np.cos(a), -np.sin(a)
    phase = 2.0 * np.pi * (X * n1 + Y * n2) / wavelength_m
    z = height_m * np.sin(phase)
    if noise_m:
        z += rng.normal(0.0, noise_m, size=z.shape)
    return z


def gst_field(**kwargs):
    """GST orientation field on the synthetic dune DEM (middle of a run)."""
    dem = synth_dune_dem(**kwargs)
    return gradient_structure_tensor(
        dem, pixel_m=PIXEL_M, x0=500000.0, y0=3000000.0,
        sigma_g_m=45.0, integration_windows_m=(500.0, 1000.0, 2000.0, 4000.0),
        coherence_min=0.15, relief_min_m=5.0)


def hand_field(az_deg, shape=(300, 300), lam=LAM, x0=500000.0, y0=3000000.0):
    """Hand-built uniform orientation field (no DEM structure)."""
    H, W = shape
    az = np.full((H, W), float(az_deg))
    coh = np.ones((H, W))
    rel = np.full((H, W), 10.0)
    valid = np.ones((H, W), bool)
    return DuneOrientationField(
        azimuth_deg=az, coherence=coh, relief_m=rel, valid=valid,
        wavelength_m=lam, pixel_m=PIXEL_M, x0=x0, y0=y0, elevation=None,
        scales_m=(500.0, 1000.0, 2000.0, 4000.0))


def candidate_line(az_deg, length_m, x0=500000.0, y0=3000000.0,
                   start=(1500.0, -6500.0)):
    """Polyline at azimuth `az_deg` (from north) inside the DEM footprint."""
    dx = start[0] * 1.0
    a = np.deg2rad(az_deg)
    p0 = (x0 + start[0], y0 + start[1])
    p1 = (p0[0] + length_m * np.sin(a), p0[1] + length_m * np.cos(a))
    return LineString([p0, p1])


def make_cand(poly, cid="CAND-G25"):
    return types.SimpleNamespace(
        candidate_id=cid, polyline_utm=poly, azimuth_deg=0.0,
        sinuosity=1.5, width_cv=0.30, skel_rows=np.array([10]),
        skel_cols=np.array([10]))


# ----------------------------------------------------- axial statistics
def test_axial_diff_deg_wraps_to_0_90():
    assert axial_diff_deg(0.0, 0.0) == pytest.approx(0.0)
    assert axial_diff_deg(0.0, 90.0) == pytest.approx(90.0)
    assert axial_diff_deg(10.0, 170.0) == pytest.approx(20.0)
    assert axial_diff_deg(45.0, 225.0) == pytest.approx(0.0)   # axial 180
    assert axial_diff_deg(5.0, 350.0) == pytest.approx(15.0)
    assert axial_diff_deg(175.0, 5.0) == pytest.approx(10.0)


def test_axial_median_handles_wraparound():
    assert axial_median_deg([5.0, 7.0, 9.0]) == pytest.approx(7.0, abs=1.0)
    # {170, 175, 5}: axial cluster straddles the 0/180 boundary
    m = axial_median_deg([170.0, 175.0, 5.0])
    assert min(abs(m - 178.0), abs(m - 2.0)) < 4.0


def test_axial_modes_bimodal_population():
    modes = axial_modes_deg([0.0, 2.0, 4.0, 88.0, 90.0, 92.0])
    assert len(modes) == 2
    # one mode near 0/180 (population {0,2,4}), one near 90
    assert min(axial_diff_deg(m, 2.0) for m in modes) < 5.0
    assert min(axial_diff_deg(m, 90.0) for m in modes) < 5.0
    # unimodal stays one mode
    assert len(axial_modes_deg([10.0, 12.0, 14.0, 11.0])) == 1


# --------------------------------------------- orientation field (GST)
def test_gst_recovers_crest_azimuth_ne_sw():
    fld = gst_field(crest_azimuth_deg=45.0)
    mid = fld.valid[100:156, 100:156]
    assert mid.mean() > 0.8
    az = np.nanmedian(fld.azimuth_deg[100:156, 100:156])
    assert axial_diff_deg(az, 45.0) < 5.0


def test_gst_recovers_crest_azimuth_ns():
    fld = gst_field(crest_azimuth_deg=0.0)
    az = np.nanmedian(fld.azimuth_deg[100:156, 100:156])
    assert axial_diff_deg(az, 0.0) < 5.0


def test_gst_coherence_and_relief_on_clean_dunes():
    fld = gst_field(crest_azimuth_deg=45.0)
    assert float(np.nanmedian(fld.coherence[100:156, 100:156])) > 0.5
    # sinusoid amplitude 12 m -> windowed relief ~ 2*height = 24 m
    assert float(np.nanmedian(fld.relief_m[100:156, 100:156])) > 12.0


def test_dominant_wavelength_fft():
    dem = synth_dune_dem(wavelength_m=600.0, noise_m=0.0)
    assert dominant_wavelength_m(dem, PIXEL_M, band_m=(300.0, 5000.0)) == \
        pytest.approx(600.0, rel=0.15)


# ---------------------------------------------------- station statistics
def test_station_stats_parallel_candidate_interdune():
    fld = gst_field(crest_azimuth_deg=45.0)
    poly = candidate_line(45.0, 5000.0)
    stats = station_alignment_stats(poly, fld, wavelength_m=LAM)
    assert stats["coverage"] > 0.9
    assert stats["mean_delta_deg"] < 10.0
    assert stats["f15"] > 0.7
    assert stats["aligned_length_m"] >= 1.5 * LAM


def test_station_stats_transverse_candidate():
    fld = gst_field(crest_azimuth_deg=45.0)
    poly = candidate_line(0.0, 5000.0)
    stats = station_alignment_stats(poly, fld, wavelength_m=LAM)
    assert stats["mean_delta_deg"] > 25.0
    assert stats["f10"] < 0.2


def test_resample_stations_spacing():
    poly = candidate_line(45.0, 5000.0)
    st = resample_stations(poly, spacing_m=100.0)
    seg = np.hypot(*(st[1:] - st[:-1]).T)
    assert seg.max() <= 101.0
    assert len(st) >= 49


# ------------------------------------------------ crest lines / crossing
def test_crest_skeleton_and_crossing_discriminator():
    fld = gst_field(crest_azimuth_deg=45.0)
    lines = crest_skeleton_lines(fld)
    assert len(lines) >= 3
    # parallel interdune candidate crosses nothing; transverse crosses
    # well above the design's 0.30 safer-than-interdune threshold
    par = candidate_line(45.0, 5000.0, start=(300.0, -6300.0))
    tra = candidate_line(0.0, 5000.0)
    assert crest_crossing_fraction(par, lines) < 0.1
    assert crest_crossing_fraction(tra, lines) > 0.30


def test_interdune_periodic_on_dune_field():
    fld = gst_field(crest_azimuth_deg=45.0)
    par = candidate_line(45.0, 700.0, start=(300.0, -6300.0))
    periodic, metrics = interdune_periodic(fld, par, LAM)
    assert periodic is True
    assert "median_spacing_m" in metrics


# -------------------------------------------------------- the gate itself
def test_gate25_rejects_interdune_corridor():
    fld = gst_field(crest_azimuth_deg=45.0)
    cand = make_cand(candidate_line(45.0, 5000.0))
    ctx = make_gate_context(dune_orientation_field=fld)
    ok, rec = gate25_dune_alignment(cand, ctx)
    assert ok is False
    assert rec["code"] == "INTERDUNE_CORRIDOR"
    assert rec["gate"] == "GATE25"
    assert rec["metrics"]["mean_delta_deg"] < 10.0


def test_gate25_passes_transverse_candidate():
    fld = gst_field(crest_azimuth_deg=45.0)
    cand = make_cand(candidate_line(0.0, 5000.0))
    ctx = make_gate_context(dune_orientation_field=fld)
    ok, rec = gate25_dune_alignment(cand, ctx)
    assert ok is True
    assert rec["code"] is None
    assert rec["metrics"]["status"] == "PASS_DELTA_ABOVE_SOFT_BAND"


def test_gate25_soft_band_cleared_by_crest_crossing():
    # delta = |65 - 45| = 20 deg -> soft band; candidate crosses the crests
    fld = gst_field(crest_azimuth_deg=45.0)
    cand = make_cand(candidate_line(65.0, 5000.0))
    ctx = make_gate_context(dune_orientation_field=fld)
    ok, rec = gate25_dune_alignment(cand, ctx)
    assert ok is True
    assert rec["metrics"]["status"] == "SOFT_FLAG_CLEARED_BY_CREST_CROSSING"


def test_gate25_short_interdune_rejected_as_periodic_family():
    # aligned (mean delta ~0) but shorter than 1.5*wavelength -> soft band,
    # never crosses a crest line, and sits in a periodic interdune family
    fld = gst_field(crest_azimuth_deg=45.0)
    cand = make_cand(candidate_line(45.0, 700.0, start=(300.0, -6300.0)))
    ctx = make_gate_context(dune_orientation_field=fld)
    ok, rec = gate25_dune_alignment(cand, ctx)
    assert ok is False
    assert rec["code"] == "INTERDUNE_CORRIDOR"
    assert rec["metrics"]["status"] == "INTERDUNE_PERIODIC_FAMILY"


def test_gate25_abstains_without_field_or_coverage():
    cand = make_cand(candidate_line(45.0, 5000.0))
    ok, rec = gate25_dune_alignment(cand, make_gate_context())
    assert ok is True
    assert rec["metrics"]["status"] == "ABSTAIN_NO_ORIENTATION_FIELD"

    fld = hand_field(45.0)
    fld.valid[:, 150:] = False          # starve the buffers of valid pixels
    poly = candidate_line(45.0, 5000.0, start=(1000.0, -28000.0))
    cand2 = make_cand(poly)
    ctx = make_gate_context(dune_orientation_field=fld)
    ok2, rec2 = gate25_dune_alignment(cand2, ctx)
    assert ok2 is True
    assert rec2["metrics"]["status"] == "ABSTAIN_LOW_VALID_COVERAGE"


def test_gate25_soft_band_unresolved_keeps_candidate():
    # hand field (no elevation -> no crest skeleton, no periodicity test)
    fld = hand_field(45.0)
    cand = make_cand(candidate_line(65.0, 5000.0))
    ctx = make_gate_context(dune_orientation_field=fld)
    ok, rec = gate25_dune_alignment(cand, ctx)
    assert ok is True
    assert rec["metrics"]["status"] == "SOFT_FLAG_UNRESOLVED_NO_CREST_DATA"


def test_gate25_bimodal_field_uses_closer_mode():
    # two interleaved dune populations (0 deg and 60 deg in 150 m column
    # blocks, Ewing et al. 2006 multi-population crest field); a candidate
    # at 58 deg must be judged against the 60 deg population via the
    # smaller axial difference over the buffer's two modes (a naive single
    # median would sit near 30 deg and wrongly soft-flag the candidate)
    H = W = 600
    az = np.full((H, W), 0.0)
    blocks = np.arange(W) // 5          # 150 m column blocks
    az[:, blocks % 2 == 1] = 60.0
    coh = np.ones((H, W))
    rel = np.full((H, W), 10.0)
    valid = np.ones((H, W), bool)
    fld = DuneOrientationField(
        azimuth_deg=az, coherence=coh, relief_m=rel, valid=valid,
        wavelength_m=None, pixel_m=PIXEL_M, x0=500000.0, y0=3000000.0,
        elevation=None, scales_m=(500.0, 1000.0))
    # candidate azimuth 58 -> min-over-modes delta = 2 deg
    a = np.deg2rad(58.0)
    p0 = (500000.0 + 15000.0, 3000000.0 - 5000.0)
    p1 = (p0[0] + 5000 * np.sin(a), p0[1] + 5000 * np.cos(a))
    cand = make_cand(LineString([p0, p1]))
    stats = station_alignment_stats(cand.polyline_utm, fld, wavelength_m=None)
    assert stats["mean_delta_deg"] < 10.0
    assert stats["bimodal_fraction"] > 0.5


def test_run_four_gates_stops_at_gate25():
    fld = gst_field(crest_azimuth_deg=45.0)
    cand = make_cand(candidate_line(45.0, 5000.0))
    ctx = make_gate_context(dune_orientation_field=fld)
    ok, recs = run_four_gates(cand, ctx)
    assert ok is False
    gates = [r["gate"] for r in recs]
    assert "GATE25" in gates
    assert gates == ["GATE1", "GATE2", "GATE25"]      # stops before GATE3
    assert recs[-1]["code"] == "INTERDUNE_CORRIDOR"


def test_run_four_gates_chain_without_field_backwards_compatible():
    # no orientation field anywhere -> historic behaviour (gates 1-4)
    cand = make_cand(candidate_line(0.0, 5000.0))
    ctx = make_gate_context()
    ok, recs = run_four_gates(cand, ctx)
    assert gates_complete(recs)
    assert ok is True or ok is False  # must not raise


def gates_complete(recs):
    return [r["gate"] for r in recs][-1] == "GATE4"
