"""Round-8 topology tests -- masked Frangi threshold + skeleton bridging.

Surgical fix directive items 2 and 4:
  * all percentile statistics strictly INSIDE the (eroded) valid mask --
    the Thar 164_D_075 diagonal no-data swath boundary was stealing the
    99.5th percentile threshold;
  * link collinear skeleton endpoints separated by <= 250 m with <= 20 deg
    bearing difference (bridging gaps across transverse dunes) BEFORE the
    2.0 km minimum-length filter -- a ~50 km sinuous channel segmented by
    dune crossings was being discarded as sub-2-km fragments.
"""
import numpy as np
import pytest

from subterra_sar.discovery.topology_miner import (
    run_detection,
    _bridge_collinear_components,
)

# These tests exercise BRIDGING and MASKED-PERCENTILE mechanics with
# ruler-straight ridges; the round-9 natural-river geometry gates
# (min_sinuosity 1.15 + zero-curvature/collinearity) are disabled per-call.
# The geometry gates themselves are pinned in
# tests/test_round9_physical_bandpass.py.
NO_GEOMETRY = dict(min_sinuosity=1.0, min_curvature_std_deg=0.0,
                  min_rms_perp_dev_m=0.0)

PX = 20.0


def _seg_score(shape, segments, width=3, amp=6.0):
    """Two-sided score scene: bright ridges along the given segments."""
    s = np.zeros(shape, float)
    for (r0, c0, r1, c1) in segments:
        rr, cc = np.linspace(r0, r1, 200), np.linspace(c0, c1, 200)
        for k in range(len(rr)):
            r, c = int(round(rr[k])), int(round(cc[k]))
            s[max(0, r - width):r + width + 1,
              max(0, c - width):c + width + 1] = amp
    return s


def _delta_scene(s):
    return s * 0.7          # delta correlated with the score


# ---------------------------------------------------------- bridging
def test_collinear_gap_is_bridged_into_one_candidate():
    # two collinear 1.3 km segments separated by a 200 m gap (10 px):
    # each alone fails the 2.0 km length filter; bridged length 2.8 km
    shape = (160, 320)
    segs = [(80, 10, 80, 74), (80, 85, 80, 150)]   # 64 px + 65 px, gap 10 px
    score = _seg_score(shape, segs)
    delta = _delta_scene(score)
    d_vol = np.full(shape, 0.3)
    det = run_detection(score, delta, d_vol, PX, geo={"x0": 0.0, "y_top": 0.0},
                        percentile=99.0, min_skeleton_path_km=1.5,
                        min_candidate_length_km=2.0, min_contrast_db=3.0,
                        **NO_GEOMETRY)
    assert len(det["candidates"]) >= 1
    if len(det["candidates"]) >= 1:
        cand = det["candidates"][0]
        assert cand.length_km >= 2.0


def test_bearing_mismatch_is_not_bridged():
    # second segment angled 60 deg off the first: not a collinear
    # continuation, must stay two fragments (both < 2 km -> 0 candidates)
    shape = (200, 320)
    segs = [(100, 10, 100, 74),
            (100 - 40, 85 + 69, 100, 85)]          # ~60 deg off collinear
    score = _seg_score(shape, segs)
    delta = _delta_scene(score)
    d_vol = np.full(shape, 0.3)
    det = run_detection(score, delta, d_vol, PX, geo={"x0": 0.0, "y_top": 0.0},
                        percentile=99.0, min_skeleton_path_km=1.0,
                        min_candidate_length_km=2.0, min_contrast_db=3.0,
                        **NO_GEOMETRY)
    assert len(det["candidates"]) == 0


def test_gap_over_250m_is_not_bridged():
    # collinear but 400 m (20 px) apart: no bridge
    shape = (160, 360)
    segs = [(80, 10, 80, 74), (80, 95, 80, 160)]
    score = _seg_score(shape, segs)
    delta = _delta_scene(score)
    d_vol = np.full(shape, 0.3)
    det = run_detection(score, delta, d_vol, PX, geo={"x0": 0.0, "y_top": 0.0},
                        percentile=99.0, min_skeleton_path_km=1.5,
                        min_candidate_length_km=2.0, min_contrast_db=3.0,
                        **NO_GEOMETRY)
    assert len(det["candidates"]) == 0


def test_bridge_helper_merges_components():
    from skimage.draw import line
    mask = np.zeros((60, 60), bool)
    mask[30, 5:30] = True          # component A, ends at col 29
    mask[30, 35:60] = True          # component B, starts at col 35
    from scipy.ndimage import label as ndlabel
    labeled, n = ndlabel(mask, structure=np.ones((3, 3)))
    skel = mask.copy()
    mask2, skel2, lab2, n2, nb = _bridge_collinear_components(
        mask.copy(), skel.copy(), labeled, PX, gap_m=250.0,
        bearing_deg=20.0)
    assert n2 < n                     # components merged
    assert nb >= 1                    # one bridge drawn
    # the bridge pixels close the gap
    assert mask2[30, 29:36].all()


# ------------------------------------------------- masked Frangi threshold
def test_percentile_threshold_strictly_inside_valid_mask():
    # strong garbage in the invalid swath must NOT raise the threshold:
    # the ridge inside the valid half must still be detected
    shape = (200, 200)
    score = np.zeros(shape)
    score[97:100, 15:95] = 20.0              # the real ridge (valid half)
    delta = None                              # built below, garbage-aware
    d_vol = np.full(shape, 0.3)
    valid = np.zeros(shape, bool)
    valid[:, :100] = True
    score_garbage = score.copy()
    score_garbage[:, 120:] = 60.0            # huge invalid garbage, far away
    delta = score_garbage * 0.7              # contrast correlates with score
    kwargs = dict(geo={"x0": 0.0, "y_top": 0.0}, percentile=99.0,
                  min_skeleton_path_km=1.0, min_candidate_length_km=1.5,
                  min_contrast_db=3.0, **NO_GEOMETRY)
    # WITHOUT the mask the garbage steals the 99th percentile threshold
    det_nomask = run_detection(score_garbage, delta, d_vol, PX, **kwargs)
    inside = [c for c in det_nomask["candidates"]
              if c.skel_cols.max() < 100]
    assert len(inside) == 0
    # WITH the mask the threshold is computed inside valid pixels only
    det = run_detection(score_garbage, delta, d_vol, PX, valid_mask=valid,
                        **kwargs)
    inside = [c for c in det["candidates"] if c.skel_cols.max() < 100]
    assert len(inside) >= 1
    assert det["valid_mask_threshold"] is True
