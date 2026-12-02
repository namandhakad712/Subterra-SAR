"""Round-10d tests -- target config must not carry silent duplicate keys.

R9M9: the Thar block defined `max_ndvi` twice (0.14 then 0.18). YAML last-wins,
so the effective farm threshold was 0.18 while a reader could still see 0.14.
R9M8: the Sahara `subwindow_basis` still named frame 057_A_010 while the
executed round-9 pair was 151_D_079.
"""
from pathlib import Path

import yaml

CONFIG = Path(__file__).resolve().parents[1] / "configs" / "targets.yaml"


class _DupDetectLoader(yaml.SafeLoader):
    """SafeLoader that refuses duplicate mapping keys."""


def _construct_mapping(loader, node, deep=False):
    keys = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in keys:
            raise ValueError(f"duplicate key {key!r} at line {key_node.start_mark.line + 1}")
        keys.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep=deep)


_DupDetectLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def test_no_duplicate_yaml_keys():
    text = CONFIG.read_text(encoding="utf-8")
    yaml.load(text, Loader=_DupDetectLoader)      # raises on duplicates


def test_thar_has_one_effective_ndvi_threshold():
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    thar = next(t for t in cfg["targets"] if t["id"] == "thar_jaisalmer_core")
    assert thar["max_ndvi"] == 0.18
    # exactly one threshold per target -- round 11 added the three Saraswati /
    # GPR targets, so the count is now derived instead of hard-coded
    assert CONFIG.read_text(encoding="utf-8").count("max_ndvi:") == \
        len(cfg["targets"])


def test_sahara_subwindow_basis_names_the_executed_frame():
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    sah = next(t for t in cfg["targets"]
               if t["id"] == "sahara_selima_wadihowar")
    basis = sah["subwindow_basis"]
    assert "151_D_079" in basis                 # executed round-9 pair
    assert "057_A_010" not in basis             # stale planning note
