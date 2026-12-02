"""Round-10 tests -- 6-panel diagnostic chips + REAL multimodal Gate 4.

Red first (TDD): these tests define the round-10 contract that the round-9
code cannot satisfy -- a 6-panel chip whose missing panels are EXPLICIT,
and a Gate 4 that consumes an actually-recorded visual verdict with full
reviewer provenance (model, prompt hash, per-panel notes) instead of the
deterministic surrogate.
"""
from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest

from subterra_sar.discovery.adversarial_falsifier import (
    gate4_multimodal_review,
    make_gate_context,
)
from subterra_sar.viz.diagnostic_chips import (
    PANEL_ORDER,
    record_visual_review,
    render_six_panel_chip,
)

RNG = np.random.default_rng(7)
SHAPE = (220, 260)


def _field(base, spread=1.0):
    return (RNG.normal(base, spread, SHAPE)).astype(np.float64)


def _candidate():
    rr = np.arange(60, 140)
    cc = (np.arange(60, 140) * 0.4 + 40).astype(int)
    return SimpleNamespace(
        candidate_id="thar_jaisalmer_core-LIVE-C001",
        skel_rows=rr, skel_cols=cc,
        length_km=2.4, sinuosity=1.22, mean_delta_db=5.1,
        mask=np.zeros(SHAPE, bool),
    )


def _full_ctx():
    rgb = np.clip(RNG.normal(0.35, 0.08, SHAPE + (3,)), 0, 1)
    return make_gate_context(
        l_hh_db=_field(-17.0), s_hh_db=_field(-13.5),
        delta_db=_field(5.0, 2.0),
        s2_rgb=rgb,
        s2_swir_clay=_field(1.4, 0.1),
        dem_relief=_field(120.0, 5.0),
        granule_label="L2_034_QPDH + S2_034_CRNA",
    )


# ---------------------------------------------------------------- chips
def test_six_panel_chip_has_all_six_panels(tmp_path):
    out = tmp_path / "chip.png"
    meta = render_six_panel_chip(_full_ctx(), _candidate(), out)
    assert out.exists() and out.stat().st_size > 5000
    assert meta["layout"] == list(PANEL_ORDER)
    assert meta["panels_missing"] == []
    assert sorted(meta["panels_present"]) == sorted(PANEL_ORDER)
    assert len(meta["sha256"]) == 64
    sidecar = json.loads(
        (tmp_path / "chip.png.manifest.json").read_text(encoding="utf-8"))
    assert sidecar["sha256"] == hashlib.sha256(out.read_bytes()).hexdigest()
    assert sidecar["synthetic"] is False


def test_missing_panels_are_explicit_never_fabricated(tmp_path):
    ctx = make_gate_context(l_hh_db=_field(-17.0), s_hh_db=_field(-13.5),
                            delta_db=_field(5.0, 2.0))
    meta = render_six_panel_chip(ctx, _candidate(), tmp_path / "chip.png")
    assert set(meta["panels_missing"]) == {"s2_rgb", "s2_swir_clay",
                                           "dem_relief"}
    assert meta["panels_present"] == ["s_hh_db", "l_hh_db",
                                      "delta_sigma_sub_db"]


def test_review_record_is_provenance_locked(tmp_path):
    log = tmp_path / "reviews.jsonl"
    meta = render_six_panel_chip(_full_ctx(), _candidate(), tmp_path / "c.png")
    rec = record_visual_review(
        meta, reviewer_model="vision-agent-test", verdict="reject",
        reason="straight canal with OSM farm bunds",
        panel_notes={"s2_swir_clay": "no clay anomaly along overlay"},
        log_path=log)
    assert len(rec["prompt_sha256"]) == 64
    assert rec["review_mode"] == "MULTIMODAL_VISUAL_REVIEW"
    saved = json.loads(log.read_text(encoding="utf-8").strip())
    assert saved == rec
    with pytest.raises(ValueError):
        record_visual_review(meta, "m", "maybe", "r")


# ---------------------------------------------------------------- gate 4
def test_gate4_rejects_on_recorded_visual_reject():
    ctx = _full_ctx()
    ctx["vision_review"] = {"verdict": "reject",
                            "reviewer_model": "vision-agent-test",
                            "prompt_sha256": "a" * 64,
                            "reason": "IGNP canal lining, ruler-straight"}
    ok, rec = gate4_multimodal_review(_candidate(), ctx)
    assert ok is False
    assert rec["code"] == "VISUAL_REVIEW_REJECT"
    assert rec["metrics"]["reviewer_model"] == "vision-agent-test"
    assert rec["metrics"]["vlm_mode"] == "MULTIMODAL_VISUAL_REVIEW"


def test_gate4_accepts_on_recorded_visual_accept():
    ctx = _full_ctx()
    ctx["vision_review"] = {"verdict": "accept",
                            "reviewer_model": "vision-agent-test",
                            "prompt_sha256": "b" * 64,
                            "reason": "sinuous dark fill crossing dune ridges"}
    ok, rec = gate4_multimodal_review(_candidate(), ctx)
    assert ok is True
    assert rec["metrics"]["vlm_mode"] == "MULTIMODAL_VISUAL_REVIEW"
    assert rec["metrics"]["reviewer_model"] == "vision-agent-test"


def test_gate4_keeps_deterministic_surrogate_when_no_review():
    ok, rec = gate4_multimodal_review(_candidate(), _full_ctx())
    assert ok is True
    assert rec["metrics"]["vlm_mode"] == "DETERMINISTIC_SURROGATE_NO_VLM_API"
