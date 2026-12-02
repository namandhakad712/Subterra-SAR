"""Round-11 guard defaults -- a falsified operator must not be a default.

The Wadi Howar control showed that the 800 m high-pass and the three geometric
guards remove real buried channels (state/round11_controls.json).  They stay in
the codebase, unit-tested and reachable by flag, but the shipped defaults must
reproduce the accepted round-9 chain.  These tests fail if someone silently
re-enables them.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location(
        "ls_delta_sigma_defaults", ROOT / "tools" / "ls_delta_sigma.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


mod = _load()


def test_highpass_is_disabled_by_default():
    assert mod.HIGHPASS_SIGMA_PX == 0.0


def test_all_confound_guards_are_off_by_default():
    g = mod.CONFOUND_GUARDS
    # the three REJECTION gates must be zero; shoulder_offset_m is only a
    # sampling parameter and is inert while shoulder_max_asym_db == 0
    assert g["prune_barb_m"] == 0.0
    assert g["shoulder_max_asym_db"] == 0.0
    assert g["min_aspect_ratio"] == 0.0


def test_the_guard_preset_keeps_the_measured_thresholds():
    p = mod.GUARD_PRESET
    assert p["prune_barb_m"] == 200.0
    assert p["shoulder_offset_m"] == 160.0
    assert p["shoulder_max_asym_db"] == 2.0
    assert p["min_aspect_ratio"] == 3.0


def test_miner_guards_are_opt_in():
    import inspect

    from subterra_sar.discovery.topology_miner import run_detection

    sig = inspect.signature(run_detection)
    assert sig.parameters["prune_barb_m"].default is None
    assert sig.parameters["shoulder_max_asym_db"].default is None
    assert sig.parameters["min_aspect_ratio"].default is None
