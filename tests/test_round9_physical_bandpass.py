"""Round-9 directive tests -- TDD (purge calibration + physical band-pass).

Covers the round-9 surgical directive items BEFORE implementation:

  * Item 2 (physics/decomposition.py): hard physical band-pass --
    reject/mask |delta_sigma_sub| > 9.5 dB (surface dihedral corner
    reflection; dry-sand penetration physically spans 3.5-9.5 dB, Schaber
    et al. 1986) and L-HH > -8.0 dB, BEFORE the MAD z-scores and the
    99.5th percentile Frangi threshold -- the +17.4..+18.9 dB Thar spikes
    are man-made dihedrals (IGNP canal linings, border fencing/culverts,
    farm walls) that hijacked the percentile threshold.
  * Item 3 (topology_miner.py + targets.yaml): min_sinuosity = 1.15 (was
    1.02) and non-zero curvature variance along the skeleton -- straight
    border fences, canals and salt bunds are deterministically rejected.
  * Item 4: multi-year MAX Sentinel-2 NDVI farm mask (> 0.18, not
    single-date), sand-basin elevation band mask (Thar lowland 75-150 m,
    > 150 m limestone plateau out; Kutch tidal mudflats < 3 m out) and the
    Kutch Panel (a) fix (range_ramp_detrend must restore the scene median
    dB baseline).
  * Item 5: strict same-radar-mode temporal pairing (DHDH<->DHDH,
    QPDH<->QPDH only; never QPDH vs DHDH).
"""
import numpy as np
import pytest

from subterra_sar.physics.decomposition import (
    DIHEDRAL_DELTA_MAX_DB,
    DIHEDRAL_LHH_MAX_DB,
    dihedral_rejection_mask,
    subsurface_decomposition,
    two_sided_anomaly_score,
)
from subterra_sar.physics.radiometry import range_ramp_detrend
from subterra_sar.discovery.topology_miner import (
    run_detection,
    longest_path_geometry,
)
from subterra_sar.ingest.asf_stream import (
    radar_mode_token,
    same_radar_mode,
    select_secondary_same_mode,
)
from subterra_sar.ingest.glo30 import elevation_band_mask
from subterra_sar.ingest.auxdata import ndvi_from_bands, ndvi_multiyear_max

PX = 20.0


# --------------------------------------------- item 2: dihedral band-pass
def test_dihedral_rejection_mask_physical_bounds():
    d = np.array([3.0, 9.5, 9.6, 18.9, -6.0, -9.6])
    m = dihedral_rejection_mask(d)
    assert list(m) == [False, False, True, True, False, True]


def test_dihedral_rejection_mask_lhh_bright():
    d = np.zeros(4)
    l_hh_db = np.array([-20.0, -8.0, -7.9, -5.0])
    m = dihedral_rejection_mask(d, l_hh_db=l_hh_db)
    assert list(m) == [False, False, True, True]


def test_two_sided_score_gates_dihedral_spikes():
    """+18 dB dihedral spikes must score ZERO and must not steal the MAD.

    The scene: mostly background + a genuine in-band channel (+6 dB, the
    RR-2 calcrete limb) + one bright dihedral wall (+18 dB).  With the
    band-pass, the dihedral pixels score 0 and the in-band z-scores stay
    moderate (uncontaminated MAD).
    """
    rng = np.random.default_rng(11)
    delta = rng.normal(0.0, 0.8, (96, 96))
    delta[20:24, 40:70] += 6.0            # genuine RR-2 in-band channel
    delta[70:74, 10:30] += 18.0           # man-made dihedral wall
    d_vol = np.full((96, 96), 0.2)
    score = two_sided_anomaly_score(delta, d_vol, threshold_db=3.5,
                                    l_hh_db=np.full((96, 96), -14.0))
    assert score[70:74, 10:30].max() == 0.0        # dihedral -> 0
    assert score[20:24, 40:70].max() > 1.0         # in-band scores
    # the in-band z-scores are NOT hijacked by the +18 dB spikes: with the
    # dihedral pixels excluded from the MAD, the background z stays sane
    assert float(np.nanmedian(score[40:56, 40:56])) == 0.0


def test_two_sided_score_lhh_bright_pixels_gated():
    delta = np.zeros((64, 64))
    delta[10:14, 30:50] = 6.0                    # in-band
    l_hh_db = np.full((64, 64), -14.0)
    l_hh_db[10:14, 30:50] = -5.0                 # but bright L-HH (dihedral)
    d_vol = np.full((64, 64), 0.2)
    score = two_sided_anomaly_score(delta, d_vol, threshold_db=3.5,
                                    l_hh_db=l_hh_db)
    assert score[10:14, 30:50].max() == 0.0


def test_subsurface_decomposition_exposes_dihedral_mask():
    rng = np.random.default_rng(12)
    shape = (96, 96)
    hh = 3e-4 + rng.normal(0, 1e-5, shape).clip(1e-8)
    hv = 3e-5 + rng.normal(0, 1e-6, shape).clip(1e-8)
    # Span_S tuned to the background Span_L (~3.6e-4) so the background
    # delta ~ 0 dB and the scene tests the band-pass, not a bulk offset
    s_hh = 3.05e-4 + rng.normal(0, 1e-6, shape).clip(1e-8)
    s_vv = 5.5e-5 + rng.normal(0, 1e-6, shape).clip(1e-8)
    # one 15 dB dihedral wall block, one 6 dB in-band channel
    hh_c = hh.copy()
    hh_c[70:74, 10:30] *= 10 ** (15.0 / 10.0)
    hh_c[20:24, 40:70] *= 10 ** (6.0 / 10.0)
    dec = subsurface_decomposition(hh_c, hv, None, s_hh, s_vv)
    rej = dec["dihedral_rejection_mask"]
    assert rej[70:74, 10:30].mean() > 0.5         # wall rejected
    assert rej[20:24, 40:70].mean() < 0.5         # channel inside the band
    assert dec["physical_band_bounds"]["delta_abs_max_db"] == \
        DIHEDRAL_DELTA_MAX_DB
    assert dec["physical_band_bounds"]["l_hh_max_db"] == DIHEDRAL_LHH_MAX_DB
    assert dec["s_anom"][70:74, 10:30].max() == 0.0


# ------------------------------------------- item 3: sinuosity + curvature
def _seg_score(shape, segments, width=3, amp=6.0):
    s = np.zeros(shape, float)
    for (r0, c0, r1, c1) in segments:
        rr, cc = np.linspace(r0, r1, 200), np.linspace(c0, c1, 200)
        for k in range(len(rr)):
            r, c = int(round(rr[k])), int(round(cc[k]))
            s[max(0, r - width):r + width + 1,
              max(0, c - width):c + width + 1] = amp
    return s


def test_ruler_straight_rideg_rejected_by_min_sinuosity():
    """A ruler-straight 4 km ridge (border fence / salt bund / canal
    lining; sinuosity ~1.01, zero curvature variance) must be rejected at
    min_sinuosity=1.15 (round-9 raised from 1.02)."""
    shape = (160, 320)
    score = _seg_score(shape, [(80, 10, 80, 210)])      # dead-straight 4 km
    delta = score * 0.7
    d_vol = np.full(shape, 0.3)
    det = run_detection(score, delta, d_vol, PX, geo={"x0": 0.0, "y_top": 0.0},
                        percentile=99.0, min_skeleton_path_km=1.5,
                        min_candidate_length_km=2.0, min_contrast_db=3.0,
                        min_sinuosity=1.15)
    assert len(det["candidates"]) == 0
    codes = [r["code"] for r in det["prefilter_rejections"]
             if r["candidate_id"].startswith("TGT")]
    assert any("SINUOSITY_LT" in c for c in codes)


def test_zero_curvature_variance_rejected():
    """Even when the sinuosity metric passes (min_sinuosity disabled here),
    a zero-curvature (collinear) skeleton is deterministically rejected."""
    shape = (160, 320)
    score = _seg_score(shape, [(80, 10, 80, 210)])
    delta = score * 0.7
    d_vol = np.full(shape, 0.3)
    det = run_detection(score, delta, d_vol, PX, geo={"x0": 0.0, "y_top": 0.0},
                        percentile=99.0, min_skeleton_path_km=1.5,
                        min_candidate_length_km=2.0, min_contrast_db=3.0,
                        min_sinuosity=1.0, min_curvature_std_deg=0.05)
    assert len(det["candidates"]) == 0
    codes = [r["code"] for r in det["prefilter_rejections"]
             if r["candidate_id"].startswith("TGT")]
    assert any("ZERO_CURVATURE_VARIANCE" in c for c in codes)


def test_sinuous_channel_survives_round9_geometry_gates():
    """A genuinely meandering reach (sinuosity >= 1.15, real curvature
    variance, 100s-of-metre lateral deviation) survives the round-9
    geometry gates (min_sinuosity 1.15 + zero-curvature/collinearity)."""
    shape = (200, 300)
    # realistic meander: wavelength 2.4 km, amplitude 400 m
    cols = np.linspace(15, 200, 300)
    rows = 100 + 20 * np.sin(2 * np.pi * cols / 120.0)
    segs = [(int(round(rows[i])), int(round(cols[i])),
             int(round(rows[i + 1])), int(round(cols[i + 1])))
            for i in range(0, 299, 5)]
    score = _seg_score(shape, segs)
    delta = score * 0.7
    d_vol = np.full(shape, 0.3)
    det = run_detection(score, delta, d_vol, PX,
                        geo={"x0": 0.0, "y_top": 0.0},
                        percentile=99.0, min_skeleton_path_km=1.5,
                        min_candidate_length_km=2.0, min_contrast_db=3.0,
                        min_sinuosity=1.15, min_curvature_std_deg=0.05,
                        min_rms_perp_dev_m=15.0)
    assert len(det["candidates"]) >= 1
    cand = det["candidates"][0]
    assert cand.sinuosity >= 1.15
    assert cand.curvature_std_deg > 0.05
    assert cand.rms_perp_dev_m > 60.0


def test_longest_path_geometry_metrics():
    """Straight path: sinuosity 1, curvature_std 0, rms dev 0.  Meander:
    all three > 0 (the round-9 Gate-1/Geometry audit metrics)."""
    straight = [(x * 20.0, 0.0) for x in range(100)]
    g = longest_path_geometry(straight)
    assert g["sinuosity"] == pytest.approx(1.0, abs=0.02)
    assert g["curvature_std_deg"] < 0.05
    assert g["rms_perp_dev_m"] < 10.0
    xs = np.arange(100) * 20.0
    ys = 500.0 * np.sin(2 * np.pi * xs / 1200.0)
    meander = list(zip(xs.tolist(), ys.tolist()))
    g2 = longest_path_geometry(meander)
    assert g2["sinuosity"] > 1.15
    assert g2["curvature_std_deg"] > 0.05
    assert g2["rms_perp_dev_m"] > 60.0


# ------------------------------------- item 4a: multi-year max NDVI mask
def test_ndvi_from_bands_formula():
    red = np.full((8, 8), 0.10)
    nir = np.full((8, 8), 0.30)
    ndvi = ndvi_from_bands(red, nir)
    assert np.allclose(ndvi, (0.30 - 0.10) / (0.30 + 0.10))


def test_ndvi_multiyear_max_catches_fallow_farms():
    """A farm block bare on the acquisition date (single-date NDVI ~0.05)
    but cropped in one of the 3 prior years must be caught by the MAX."""
    shape = (64, 64)
    bands = []
    for year in range(3):
        red = np.full(shape, 0.30)
        nir = np.full(shape, 0.25)
        if year == 1:                       # cropped in year 2 of 3
            red[20:40, 20:40] = 0.08
            nir[20:40, 20:40] = 0.45
        bands.append((red, nir))
    mx = ndvi_multiyear_max(bands)
    assert float(mx[20:40, 20:40].max()) > 0.18      # farm caught by the max
    assert float(mx[0:10, 0:10].max()) < 0.18       # desert stays low
    # single-date (acquisition-date, year 0) would MISS it:
    single = ndvi_from_bands(*bands[0])
    assert float(single[20:40, 20:40].max()) < 0.18


def test_ndvi_multiyear_max_empty_degrades():
    assert ndvi_multiyear_max([]) is None


# -------------------------------- item 4b: elevation band / mudflat masks
def test_elevation_band_mask_keeps_thar_lowland():
    dem = np.array([60.0, 75.0, 120.0, 150.0, 150.1, 220.0])
    m = elevation_band_mask(dem, min_m=75.0, max_m=150.0)
    assert list(m) == [False, True, True, True, False, False]


def test_elevation_band_mask_kutch_mudflat():
    dem = np.array([0.5, 2.9, 3.0, 12.0, 40.0])
    m = elevation_band_mask(dem, min_m=3.0, max_m=None)
    assert list(m) == [False, False, True, True, True]


# ------------------------------------- item 4c: Kutch median dB baseline
def test_range_ramp_detrend_restores_scene_median():
    """Round-9 item 4: after the Kutch degree-1 detrend the scene MEDIAN
    dB baseline must be restored, else Panel (a) (fixed -28..-8 dB gray
    scale) clips solid white (the detrended scene was centred ~0 dB)."""
    rng = np.random.default_rng(21)
    H, W = 200, 200
    yy, xx = np.mgrid[0:H, 0:W]
    img = -15.0 + 0.02 * xx - 0.01 * yy + rng.normal(0, 0.2, (H, W))
    img[80:84, 40:120] += 6.0
    det = range_ramp_detrend(img, degree=1, restore_median=True)
    med_in = float(np.median(img))
    med_out = float(np.nanmedian(det))
    assert med_out == pytest.approx(med_in, abs=0.3)     # baseline restored
    # the ramp itself is still removed (no residual trend):
    col_means = np.nanmean(det, axis=0)
    assert abs(float(col_means[-1] - col_means[0])) < 1.0
    # the channel is preserved (RELATIVE to the restored baseline -- the
    # detrended dB field is absolute again, not ~0-centred)
    assert det[80:84, 40:120].max() > med_in + 4.0
    # legacy behaviour (no restore) keeps the near-zero-centred residual
    det0 = range_ramp_detrend(img, degree=1, restore_median=False)
    assert abs(float(np.nanmedian(det0))) < 0.2


# ------------------------------------- item 5: same-mode temporal pairing
def test_radar_mode_token_extraction():
    a = ("NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_"
         "20261023T140555_P05036_N_F_J_001")
    assert radar_mode_token(a) == "DHDH"
    b = ("NISAR_L2_PR_GCOV_034_164_D_075_2005_QPDH_A_20261104T140521_"
         "20261104T140556_P05036_N_F_J_001")
    assert radar_mode_token(b) == "QPDH"
    c = "NISAR_S2_PR_GCOV_034_164_D_075_2500_CRNA_A_20261104T140521"
    assert radar_mode_token(c) == "CRNA"
    assert radar_mode_token("garbage-id") is None


def test_same_radar_mode():
    a = "NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_x"
    b = "NISAR_L2_PR_GCOV_035_164_D_075_4005_DHDH_A_y"
    q = "NISAR_L2_PR_GCOV_034_164_D_075_2005_QPDH_A_z"
    assert same_radar_mode(a, b) is True
    assert same_radar_mode(a, q) is False          # DHDH vs QPDH forbidden
    assert same_radar_mode(a, "garbage") is False


def test_select_secondary_same_mode_never_cross_mode():
    """The 12/24-day temporal-persistence secondary must be a SAME-mode
    different-date granule: the newest different-date QPDH is skipped in
    favour of the older DHDH; when no same-mode pair exists -> None
    (temporal persistence honestly UNAVAILABLE, never cross-compared)."""
    primary = ("NISAR_L2_PR_GCOV_035_164_D_075_4005_DHDH_A_20261116")
    entries = [
        ("qpdh-20261210",
         "NISAR_L2_PR_GCOV_036_164_D_075_2005_QPDH_A_20261210", "2026-12-10"),
        ("dh-20261128",
         "NISAR_L2_PR_GCOV_034_164_D_075_4005_DHDH_A_20261128", "2026-11-28"),
        ("dh-sameday",
         "NISAR_L2_PR_GCOV_035b_164_D_075_4005_DHDH_A_20261116", "2026-11-16"),
    ]
    gid, url, acq = select_secondary_same_mode(entries, primary, "2026-11-16")
    assert url.endswith("20261128")               # same-mode DHDH, other date
    # no same-mode different-date entry at all -> None
    only_qpdh = [("q", "NISAR_L2_PR_GCOV_036_164_D_075_2005_QPDH_A_20261210",
                  "2026-12-10")]
    assert select_secondary_same_mode(only_qpdh, primary, "2026-11-16") is None


def test_mode_bearing_id_prefers_token_carrier():
    """Real CMR entry ids are OPAQUE provider ids (G4410701879-ASF) carrying
    no mode token; the granule URL embeds the full name with _4005_DHDH_A_.
    mode_bearing_id must return the URL when the gid carries no token, so
    the same-mode selector can pair through provider-id entries."""
    from subterra_sar.ingest.asf_stream import mode_bearing_id
    opaque_gid = "G4410701879-ASF"
    url = ("https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/"
           "NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_x/"
           "NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_x.h5")
    assert mode_bearing_id(opaque_gid, url) == url      # URL carries it
    named_gid = "NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521"
    assert mode_bearing_id(named_gid, url) == named_gid  # gid carries it
    assert mode_bearing_id("G123-ASF", "no-token-here") is None


def test_select_secondary_pairs_through_opaque_cmr_ids():
    """End-to-end regression: the primary's CMR id is an opaque provider id
    (G...-ASF) while the granule URL carries _2005_DHDH_A_; the selector
    must still pair the 2026-11-15 DHDH partner and never the SHSH."""
    from subterra_sar.ingest.asf_stream import (
        mode_bearing_id,
        radar_mode_token,
        same_radar_mode,
    )
    p_gid = "G4410701879-ASF"
    p_url = ("https://host/NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_"
             "20261022T162939_20261022T163013_P05036_N_F_J_001.h5")
    entries = [
        ("G4411111111-ASF",
         "https://host/NISAR_L2_PR_GCOV_034_151_D_080_2005_SHSH_A_"
         "20261103T162939_20261103T163013_P05036_N_F_J_001.h5",
         "2026-11-03T16:29:39Z"),
        ("G4412222222-ASF",
         "https://host/NISAR_L2_PR_GCOV_035_151_D_080_2005_DHDH_A_"
         "20261115T162939_20261115T163014_P05036_N_F_J_001.h5",
         "2026-11-15T16:29:39Z"),
    ]
    pid = mode_bearing_id(p_gid, p_url)
    assert pid == p_url
    assert radar_mode_token(pid) == "DHDH"
    gid2, url2, acq2 = select_secondary_same_mode(entries, pid,
                                                  "2026-10-22T16:29:39Z")
    assert url2.endswith("20261115T163014_P05036_N_F_J_001.h5")
    assert acq2.startswith("2026-11-15")
    assert same_radar_mode(mode_bearing_id(gid2, url2), pid) is True
