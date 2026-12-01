"""Round-8 polarity-aware physics tests -- TDD (surgical fix directive).

McCauley et al. (1986) RR-1/RR-2 (docs/literature_review.md): buried
paleochannels appear BOTH as dark unconsolidated fill AND bright
calcrete/caliche-cemented gravel.  These tests pin the two-sided
(polarity-aware) machinery BEFORE implementation:

  * Span-based delta_sigma_sub = 10log10(Span_L) - 10log10(Span_S)
    (Span_L = HHHH + 2*HVHV [DHDH] / + VVVV [quad];
     Span_S = RHRH + RVRV [CRNA compact trace]);
  * BOTH signs hunted at |delta| > 3.5 dB (+ = buried calcrete/gravel
    under smooth sand, RR-2; - = smooth buried alluvial fill under a
    rough surface, RR-1);
  * L-only fallback: two-sided local-background contrast
    |L_HH_dB - local_median(2.5 km window)|;
  * masked robust z-scores (MAD strictly inside the valid mask);
  * valid-mask erosion (500 m swath-edge exclusion);
  * Kutch range-ramp (2-D polynomial) detrending.
"""
import numpy as np
import pytest

from subterra_sar.physics.decomposition import (
    compact_span_power,
    span_power,
    two_sided_anomaly_score,
    two_sided_delta_sigma_sub_db,
    two_sided_local_contrast_db,
)
from subterra_sar.physics.radiometry import (
    erode_valid_mask,
    lin_to_db,
    range_ramp_detrend,
    robust_zscore,
)


# ------------------------------------------------------------ Span proxies
def test_span_power_dual_and_quad():
    hh = np.full((8, 8), 1e-4)
    hv = np.full((8, 8), 1e-5)
    vv = np.full((8, 8), 2e-4)
    d = span_power(hh, hv, None)                 # DHDH: HH + 2HV
    assert np.allclose(d, 1e-4 + 2e-5)
    q = span_power(hh, hv, vv)                    # quad: HH + 2HV + VV
    assert np.allclose(q, 1e-4 + 2e-5 + 2e-4)


def test_compact_span_power_is_covariance_trace():
    rhrh = np.full((8, 8), 1e-4)
    rvrv = np.full((8, 8), 3e-5)
    assert np.allclose(compact_span_power(rhrh, rvrv), 1e-4 + 3e-5)


# ------------------------------------------------- two-sided Span delta
def test_two_sided_delta_span_formula_and_both_signs():
    rng = np.random.default_rng(3)
    shape = (64, 64)
    # bright calcrete under smooth sand: L Span 6 dB above S Span -> +6 dB
    l_bright = 4e-4 + rng.normal(0, 1e-6, shape).clip(1e-8)
    s_dark = 1e-4 + rng.normal(0, 1e-6, shape).clip(1e-8)
    d = two_sided_delta_sigma_sub_db(l_bright, s_dark)
    assert float(np.median(d)) == pytest.approx(10 * np.log10(4.0), abs=0.5)
    # dark fill under rough surface: L Span 5 dB below S Span -> -5 dB
    d2 = two_sided_delta_sigma_sub_db(s_dark, l_bright)
    assert float(np.median(d2)) == pytest.approx(-10 * np.log10(4.0), abs=0.5)


def test_two_sided_anomaly_score_hunts_both_polarities():
    delta = np.zeros((64, 64))
    delta[10:14, 40:58] = +6.0        # RR-2 calcrete
    delta[40:44, 6:24] = -6.0         # RR-1 dark fill
    d_vol = np.full((64, 64), 0.2)
    score = two_sided_anomaly_score(delta, d_vol, threshold_db=3.5)
    assert score.max() > 1.0
    assert score[10:14, 40:58].max() > 1.0       # both polarities score
    assert score[40:44, 6:24].max() > 1.0
    assert score[30:34, 30:34].max() < 0.05      # background suppressed


# ------------------------------------------- L-only two-sided contrast
def test_two_sided_local_contrast_catches_dark_and_bright():
    rng = np.random.default_rng(5)
    img = -15.0 + rng.normal(0, 0.3, (240, 240))
    img[60:66, 150:200] = -21.0        # RR-1 dark channel
    img[180:186, 20:70] = -9.0         # RR-2 bright calcrete
    c = two_sided_local_contrast_db(img, window_m=2500.0, pixel_m=20.0)
    assert c.max() > 4.0
    assert c[60:66, 150:200].max() > 4.0        # dark side scores
    assert c[180:186, 20:70].max() > 4.0        # bright side scores
    assert float(np.median(c[100:140, 100:140])) < 1.0   # background ~ 0


def test_two_sided_local_contrast_respects_mask():
    rng = np.random.default_rng(6)
    img = -15.0 + rng.normal(0, 0.3, (240, 240))
    mask = np.zeros((240, 240), bool)
    mask[:, :60] = True                  # only the left strip is valid
    img[:, :60] = -15.0 + 10.0           # garbage outside must be ignored
    c = two_sided_local_contrast_db(img, valid_mask=mask, window_m=2500.0,
                                    pixel_m=20.0)
    # valid region stays near zero contrast despite garbage outside
    assert float(np.nanmedian(c[:, :60])) < 2.5


# ------------------------------------------------- masked robust z-score
def test_robust_zscore_masked_excludes_swath_garbage():
    rng = np.random.default_rng(7)
    x = rng.normal(0.0, 1.0, (64, 64))
    valid = np.zeros((64, 64), bool)
    valid[:, :32] = True
    x[:, 32:] += 50.0                    # swath garbage outside the mask
    z = robust_zscore(x, mask=valid)
    assert float(np.nanmax(np.abs(z[:, :32]))) < 6.0   # inside: sane
    assert np.all(np.isnan(z[:, 32:]))                 # outside: nan


def test_erode_valid_mask_shrinks_by_500m():
    from skimage.morphology import binary_erosion, disk
    valid = np.zeros((120, 120), bool)
    valid[10:110, 10:110] = True          # 100 px square at 20 m = 2 km
    e = erode_valid_mask(valid, erosion_m=500.0, pixel_m=20.0)
    # 25 px erosion: square shrinks from 100 px to ~50 px per side
    assert e.sum() < valid.sum()
    ys, xs = np.nonzero(e)
    assert ys.min() >= 33 and ys.max() <= 86 and xs.min() >= 33
    # reference check against skimage disk erosion
    ref = binary_erosion(valid, disk(25))
    assert e.sum() == pytest.approx(ref.sum(), rel=0.05)


# ---------------------------------------------------- Kutch range detrend
def test_range_ramp_detrend_removes_se_gradient():
    rng = np.random.default_rng(9)
    H, W = 200, 200
    yy, xx = np.mgrid[0:H, 0:W]
    ramp = -15.0 + 0.02 * xx - 0.01 * yy       # SE incidence/moisture ramp
    img = ramp + rng.normal(0, 0.2, (H, W))
    img[80:84, 40:120] += 6.0                   # the target channel
    det = range_ramp_detrend(img, degree=1)
    # round-9: the scene median dB baseline is RESTORED (Panel (a) fix --
    # the round-8 behaviour centred the detrended scene ~0 dB and the
    # fixed -28..-8 dB gray scale clipped solid white).  The restored
    # median is the MASKED-INPUT scene median (the ramp itself shifts it
    # off the nominal -15 dB centre).
    assert float(np.nanmedian(det)) == pytest.approx(float(np.median(img)),
                                                     abs=0.3)
    # the ramp itself is removed (no residual range trend)
    col_means = np.nanmean(det, axis=0)
    assert abs(float(col_means[-1] - col_means[0])) < 1.0
    assert float(np.nanstd(det)) < 1.2          # variance collapsed
    # the channel is preserved (RELATIVE to the restored absolute baseline)
    assert det[80:84, 40:120].max() > float(np.median(img)) + 4.0
    # legacy (pre-round-9) behaviour keeps the near-zero-centred residual
    det_nomed = range_ramp_detrend(img, degree=1, restore_median=False)
    assert abs(float(np.nanmean(det_nomed))) < 0.2
    # masked fit: garbage far outside must not bias the ramp
    img2 = img.copy()
    img2[:, 170:] = 40.0
    m2 = np.zeros((H, W), bool)
    m2[:, :170] = True
    det2 = range_ramp_detrend(img2, mask=m2, degree=1)
    assert abs(float(np.nanmean(det2[:, :170]))
               - float(np.median(img2[:, :170]))) < 0.3
