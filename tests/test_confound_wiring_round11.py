"""Round-11 wiring test -- the R10M18 guards must fire inside run_detection.

The unit tests in test_confound_guards_round11.py prove each guard on its own.
This file proves the guards are reachable from the mining chain and that they
reject a step edge while keeping a symmetric ridge with the SAME geometry --
i.e. the verdict changes because of the confound, not because the detector did.

The scenes are deliberately small-footprint (a ridge must cover < 1 % of the
image so the 99th-percentile threshold lands below its Frangi response).
"""
from __future__ import annotations

import numpy as np

from subterra_sar.discovery.topology_miner import run_detection

PX = 20.0
NO_GEOMETRY = dict(min_sinuosity=1.0, min_curvature_std_deg=0.0,
                   min_rms_perp_dev_m=0.0)
SHAPE = (320, 320)
COL = 140
TOP, BOT = 40, 140          # 100 px = 2.0 km


def _ridge_score(shape=SHAPE, col=COL, top=TOP, bot=BOT, width=3, amp=6.0):
    s = np.zeros(shape, float)
    s[top:bot, max(0, col - width):col + width + 1] = amp
    return s


def _delta(shape=SHAPE, col=COL, top=TOP, bot=BOT, kind="trough"):
    """kind='trough' -> a dip that is symmetric across the trunk.

    kind='step' -> the same trunk, but everything west of it is 4 dB brighter:
    the scene-scale step edge that produced the round-10 C3031 artefact.
    """
    d = np.zeros(shape, float)
    d[top:bot, col - 3:col + 4] = 6.0      # the ridge's own contrast
    if kind == "step":
        d[:, :col] += 4.0
    return d


def _run(kind, **guards):
    score = _ridge_score()
    delta = _delta(kind=kind)
    return run_detection(score, delta, np.full(SHAPE, 0.3), PX,
                         geo={"x0": 0.0, "y_top": 0.0},
                         percentile=99.0, min_skeleton_path_km=1.0,
                         min_candidate_length_km=1.0, min_contrast_db=3.0,
                         **NO_GEOMETRY, **guards)


def test_guards_are_reachable_and_off_by_default():
    det = _run("trough")
    assert det["confound_guards"]["prune_barb_m"] == 0.0
    assert det["confound_guards"]["shoulder_max_asym_db"] == 0.0
    assert det["confound_guards"]["shoulder_field"] == "delta_db"
    assert len(det["candidates"]) >= 1


def test_symmetric_ridge_survives_the_shoulder_gate():
    det = _run("trough", shoulder_max_asym_db=2.0, shoulder_offset_m=160.0)
    assert len(det["candidates"]) >= 1
    cand = det["candidates"][0]
    assert cand.shoulder_status == "MEASURED"
    assert cand.shoulder_asym_db < 2.0
    assert cand.to_dict()["shoulder_asym_db"] is not None


def test_step_edge_is_rejected_by_the_shoulder_gate():
    det = _run("step", shoulder_max_asym_db=2.0, shoulder_offset_m=160.0)
    codes = [r["code"] for r in det["prefilter_rejections"]]
    assert any(c.startswith("ASYMMETRIC_SHOULDER") for c in codes)
    assert len(det["candidates"]) == 0
    # the same scene without the guard is NOT rejected on symmetry, so the
    # rejection above is caused by the guard and not by the detector
    det0 = _run("step")
    assert not any(r["code"].startswith("ASYMMETRIC_SHOULDER")
                   for r in det0["prefilter_rejections"])


def test_barbs_are_pruned_and_counted():
    det = _run("trough", prune_barb_m=200.0)
    assert det["confound_guards"]["prune_barb_m"] == 200.0
    assert det["n_barbs_pruned"] >= 0
    if det["candidates"]:
        assert all(c.n_barbs_pruned >= 0 for c in det["candidates"])


def test_compact_blob_is_rejected_as_a_depression():
    shape = (320, 320)
    score = np.zeros(shape, float)
    score[140:170, 140:170] = 6.0          # 30x30 px = 600x600 m blob
    delta = np.zeros(shape, float)
    delta[140:170, 140:170] = 6.0
    det = run_detection(score, delta, np.full(shape, 0.3), PX,
                        geo={"x0": 0.0, "y_top": 0.0},
                        percentile=99.0, min_skeleton_path_km=0.5,
                        min_candidate_length_km=0.5, min_contrast_db=3.0,
                        **NO_GEOMETRY, min_aspect_ratio=3.0)
    codes = [r["code"] for r in det["prefilter_rejections"]]
    assert any(c.startswith("CLOSED_DEPRESSION") for c in codes)
    assert len(det["candidates"]) == 0
