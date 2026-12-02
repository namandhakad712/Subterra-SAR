"""Round-11 sweep tests -- same-mode temporal persistence rule.

The rule is frozen: a candidate persists when >=25% of its buffered centerline
overlaps a candidate of the second date, and the reverse direction is reported
too.  These tests pin the arithmetic on synthetic polylines so a real run cannot
silently report persistence from a single direction.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location(
        "round11_sweep", ROOT / "tools" / "round11_sweep.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sweep = _load()


def _rec(coords, cid="C1"):
    return {"screened_candidates": [
        {"candidate_id": cid, "geometry_lonlat": coords}]}


LINE = [[72.70, 28.80], [72.75, 28.83], [72.80, 28.85], [72.85, 28.88]]


def test_identical_centerlines_persist():
    res = sweep.persistence(_rec(LINE), _rec(LINE))
    assert res["n_persisting"] == 1
    assert res["a_to_b"][0]["overlap"] > 0.9
    assert res["bidirectional"] is True


def test_disjoint_centerlines_do_not_persist():
    far = [[73.25, 29.15], [73.30, 29.18]]
    res = sweep.persistence(_rec(LINE), _rec(far))
    assert res["n_persisting"] == 0
    assert res["bidirectional"] is False
    assert res["a_to_b"][0]["overlap"] == 0.0


def test_one_direction_only_is_not_bidirectional():
    # date B has a much longer line that swallows A's line: A->B is 1.0, but
    # B->A is small, so the verdict must not claim bidirectional persistence
    long_b = [[72.60, 28.70], [72.70, 28.80], [72.90, 28.90],
              [73.00, 28.95], [73.10, 29.00]]
    res = sweep.persistence(_rec(LINE), _rec(long_b, "C9"))
    assert res["a_to_b"][0]["persists_a_to_b"] is True
    assert res["b_to_a"][0]["persists_b_to_a"] is False
    assert res["bidirectional"] is False


def test_partial_overlap_uses_the_frozen_fraction():
    # a short stub overlapping ~1/3 of A's length
    stub = [[72.78, 28.84], [72.82, 28.86]]
    res = sweep.persistence(_rec(LINE), _rec(stub, "C5"), min_persist=0.25)
    assert res["a_to_b"][0]["persists_a_to_b"] is True
    res_strict = sweep.persistence(_rec(LINE), _rec(stub, "C5"),
                                   min_persist=0.95)
    assert res_strict["a_to_b"][0]["persists_a_to_b"] is False


def test_empty_dates_are_handled():
    res = sweep.persistence({"screened_candidates": []},
                            {"screened_candidates": []})
    assert res["n_persisting"] == 0
    assert res["bidirectional"] is False
