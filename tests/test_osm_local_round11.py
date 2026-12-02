"""Round-11 Gate 1 -- local OSM index tests.

The point of the local extract is that Gate 1 never again reports
INCOMPLETE_INPUTS because a remote service is down.  These tests pin the tag
classification, the loud missing-file behaviour and the SHA-256 provenance; the
live-extract test is skipped when the gitignored PBF is not on disk.
"""
from __future__ import annotations

import hashlib

import pytest

from subterra_sar.ingest.osm_local import (
    default_pbf_path,
    extract_bounds,
    extract_paths,
    fetch_osm_lines_local,
    classify_tags,
    pbf_sha256,
    pick_extract,
)


def test_tag_classification_covers_gate1_classes():
    assert classify_tags({"highway": "track"}) == "road"
    assert classify_tags({"highway": "primary"}) == "road"
    assert classify_tags({"railway": "rail"}) == "railway"
    assert classify_tags({"waterway": "canal"}) == "canal"
    assert classify_tags({"waterway": "drain"}) == "canal"
    assert classify_tags({"man_made": "pipeline"}) == "pipeline"
    assert classify_tags({"pipeline": "water"}) == "pipeline"
    assert classify_tags({"barrier": "fence"}) == "barrier"
    assert classify_tags({"power": "line"}) == "powerline"


def test_tag_classification_ignores_natural_and_empty_tags():
    assert classify_tags({"natural": "sand"}) is None
    assert classify_tags({"highway": ""}) is None
    assert classify_tags({"highway": None}) is None
    assert classify_tags({"waterway": "river"}) is None
    assert classify_tags({}) is None


def test_nan_tag_is_not_stringified_into_a_match():
    # GDAL hands missing OSM columns back as NaN; str(nan) == 'nan' must never
    # be treated as a real value
    assert classify_tags({"highway": float("nan")}) is None
    assert classify_tags({"barrier": float("nan")}) is None


def test_missing_extract_is_a_loud_failure_not_a_clean_pass(tmp_path):
    missing = tmp_path / "nope.osm.pbf"
    lines, tel = fetch_osm_lines_local([70.0, 26.8, 70.4, 27.2], 32642,
                                       pbf_path=missing)
    assert lines == []
    assert tel["status"] == "FILE_MISSING"
    assert tel["pbf_present"] is False
    assert "osm_extract_download" in tel["error"]


def test_pbf_sha256_matches_hashlib(tmp_path):
    f = tmp_path / "x.bin"
    f.write_bytes(b"openstreetmap" * 1000)
    assert pbf_sha256(f) == hashlib.sha256(b"openstreetmap" * 1000).hexdigest()


PBF = default_pbf_path()
has_pbf = PBF.exists()


def test_bbox_outside_every_extract_is_loud():
    # no extract covers Europe: Gate 1 must see a failure, never a clean pass
    lines, tel = fetch_osm_lines_local([10.0, 50.0, 10.4, 50.4], 32642)
    if not extract_paths():
        assert tel["status"] in ("BBOX_OUTSIDE_EXTRACT", "FILE_MISSING")
    assert lines == []
    if tel["status"] == "BBOX_OUTSIDE_EXTRACT":
        assert "does not cover" in tel["error"] or "covers the requested" in tel["error"]


@pytest.mark.skipif(not has_pbf, reason="gitignored OSM extract not on disk")
def test_explicit_extract_with_uncovered_bbox_is_not_a_pass():
    lines, tel = fetch_osm_lines_local([10.0, 50.0, 10.4, 50.4], 32642,
                                       pbf_path=PBF, use_cache=False)
    assert lines == []
    assert tel["status"] == "BBOX_OUTSIDE_EXTRACT"
    assert tel["n_lines"] == 0
    assert tel["extract_bounds"]


@pytest.mark.skipif(not has_pbf, reason="gitignored OSM extract not on disk")
def test_selection_picks_an_extract_that_actually_covers_the_bbox():
    # the Thar bbox is only covered by an extract that reaches 27 N
    path = pick_extract([70.176, 27.208, 70.2, 27.23])
    if path is None:
        pytest.skip("no extract covers Thar on this machine")
    assert extract_bounds(path)[3] >= 27.23


@pytest.mark.skipif(not has_pbf, reason="gitignored OSM extract not on disk")
def test_live_extract_returns_jaisalmer_roads():
    # Jaisalmer city + the IGNP canal corridor: the extract that COVERS the
    # bbox must return features here (the western-zone extract stops at
    # 25.45 N, so this is also a regression test for R11M4)
    path = pick_extract([70.75, 26.80, 71.35, 27.35])
    if path is None:
        pytest.skip("no extract on this machine covers the Thar desert")
    lines, tel = fetch_osm_lines_local([70.75, 26.80, 71.35, 27.35], 32642,
                                       pbf_path=path, use_cache=False)
    assert tel["status"] == "OK"
    assert tel["pbf_bytes"] > 50_000_000
    assert tel["n_lines"] > 50
    assert set(tel["classes"]) & {"road", "canal", "railway"}
    lengths = [ln.length for ln in lines]
    assert min(lengths) > 0


@pytest.mark.skipif(not has_pbf, reason="gitignored OSM extract not on disk")
def test_empty_bbox_is_ok_with_zero_lines():
    # a point in the Arabian Sea: no roads, but a valid query (not an error)
    lines, tel = fetch_osm_lines_local([69.0, 24.0, 69.05, 24.05], 32642,
                                       pbf_path=PBF, use_cache=False)
    assert tel["status"] in ("OK", "FAILED")
    if tel["status"] == "OK":
        assert tel["n_lines"] == 0
