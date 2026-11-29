"""Byte-range streaming reader tests (blueprint Sections 3.2 / 4.1 Step 2).

Written BEFORE implementation (TDD). A local HDF5 granule with the exact
NISAR L2_GCOV layout validates: dynamic dataset-path verification, UTM
bbox -> array slice index computation BEFORE any pixel read, descending
northing handling, and graceful anonymous-CMR telemetry when the network
or credentials are unavailable.
"""
import numpy as np
import pytest

from subterra_sar.ingest.asf_stream import (
    NisarGcovReader,
    cmr_granule_query,
    get_earthdata_credentials,
    stream_granule_slice,
)

from tests.conftest import GRANULE_ID


def test_reader_verifies_blueprint_dataset_paths(nisar_test_granule):
    path, meta = nisar_test_granule
    reader = NisarGcovReader.open_file(path, band="L")
    assert reader.granule_id == GRANULE_ID
    assert reader.epsg == 32642
    assert reader.shape == (meta["nr"], meta["nc"])
    reader.close()


def test_reader_missing_dataset_raises_with_exact_path(nisar_test_granule):
    import h5py
    path, meta = nisar_test_granule
    broken = path.replace(".h5", "_broken.h5")
    with h5py.File(path, "r") as src, h5py.File(broken, "w") as dst:
        src.copy("science", dst)
        del dst["/science/LSAR/GCOV/grids/frequencyA/HVHV"]
    with pytest.raises(FileNotFoundError) as ei:
        NisarGcovReader.open_file(broken, band="L")
    assert "/science/LSAR/GCOV/grids/frequencyA/HVHV" in str(ei.value)


def test_reader_bbox_slice_exact_pixels(nisar_test_granule):
    """Slice indices must be computed in UTM space before reading pixels."""
    path, meta = nisar_test_granule
    x, y, px = meta["x"], meta["y"], meta["px"]
    r0, r1, c0, c1 = 10, 50, 100, 140  # rows 10..49, cols 100..139
    bbox = (x[c0] - px / 2 + 0.01, y[r1 - 1] - px / 2 + 0.01,
            x[c1 - 1] + px / 2 - 0.01, y[r0] + px / 2 - 0.01)
    reader = NisarGcovReader.open_file(path, band="L")
    data = reader.read_bbox(bbox)
    assert data["HH"].shape == (r1 - r0, c1 - c0)
    assert data["HV"].shape == (r1 - r0, c1 - c0)
    assert np.allclose(data["HH"], meta["hhhh"][r0:r1, c0:c1], rtol=1e-6)
    assert np.allclose(data["HV"], meta["hvhv"][r0:r1, c0:c1], rtol=1e-6)
    assert np.allclose(data["VV"], meta["vvvv"][r0:r1, c0:c1], rtol=1e-6)
    reader.close()


def test_reader_clamps_bbox_larger_than_granule(nisar_test_granule):
    path, meta = nisar_test_granule
    reader = NisarGcovReader.open_file(path, band="L")
    data = reader.read_bbox((0.0, 0.0, 9e9, 9e9))
    assert data["HH"].shape == (meta["nr"], meta["nc"])
    reader.close()


def test_reader_returns_utm_georeference(nisar_test_granule):
    path, meta = nisar_test_granule
    reader = NisarGcovReader.open_file(path, band="L")
    data = reader.read_bbox((meta["x"][50], meta["y"][120],
                             meta["x"][150], meta["y"][20]))
    assert data["epsg"] == 32642
    assert data["x"][0] == pytest.approx(meta["x"][50], abs=1e-6)
    assert data["y"][0] == pytest.approx(meta["y"][20], abs=1e-6)
    reader.close()


def test_credentials_absent_returns_none(monkeypatch, tmp_path):
    monkeypatch.delenv("EARTHDATA_USERNAME", raising=False)
    monkeypatch.delenv("EARTHDATA_PASSWORD", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))  # no ~/.netrc there
    assert get_earthdata_credentials() is None


def test_credentials_from_env(monkeypatch):
    monkeypatch.setenv("EARTHDATA_USERNAME", "agent0_test")
    monkeypatch.setenv("EARTHDATA_PASSWORD", "not-a-real-secret")
    monkeypatch.setenv("HOME", "/nonexistent")  # bypass any real ~/.netrc
    creds = get_earthdata_credentials()
    assert creds is not None and creds.username == "agent0_test"


class _FakeResponse:
    def __init__(self, payload, hits):
        self._payload = payload
        self.headers = {"CMR-Hits": str(hits)}
        self.status_code = 200

    def json(self):
        return self._payload


def test_cmr_query_parses_hits_and_granule_ids():
    fake = _FakeResponse(
        {"feed": {"entry": [{"id": "G1"}, {"id": "G2"}]}}, hits=57
    )
    res = cmr_granule_query(
        short_name="NISAR_L2_GCOV_V1",
        bbox=[70.35, 26.65, 71.15, 27.35],
        temporal=("2026-10-21", "2026-11-28"),
        request_fn=lambda url, params: fake,
    )
    assert res["http_status"] == 200
    assert res["hits"] == 57
    assert res["granule_ids"] == ["G1", "G2"]


def test_cmr_query_network_failure_is_captured_not_raised():
    def _boom(url, params):
        raise ConnectionError("sandbox network unreachable")

    res = cmr_granule_query(
        short_name="NISAR_L2_GCOV_V1", bbox=[0, 0, 1, 1],
        request_fn=_boom,
    )
    assert res["status"] == "NETWORK_UNAVAILABLE"
    assert "network unreachable" in res["error"]
    assert res["granule_ids"] == []


def test_reader_opens_dhdh_granule_without_vv(nisar_dhdh_test_granule):
    """Real NISAR Thar acquisitions are DHDH (HH/HV only, no VVVV dataset).
    The reader must open them and read_bbox must omit the absent channel
    so the dual-pol decomposition path (see physics tests) can consume it."""
    path, meta = nisar_dhdh_test_granule
    reader = NisarGcovReader.open_file(path, band="L")
    try:
        assert reader.granule_id == "NISAR_L2_GCOV_TEST_DHDH"
        assert reader.shape == (meta["nr"], meta["nc"])
        bbox = (meta["x"][10], meta["y"][-10], meta["x"][-10], meta["y"][10])
        data = reader.read_bbox(bbox)
        assert "VV" not in data
        assert data["HH"].shape == data["HV"].shape
        assert data["HH"].size > 0
    finally:
        reader.close()


def test_open_https_accepts_prebuilt_fsspec_filesystem(nisar_dhdh_test_granule):
    """EDL bearer-token streaming: earthaccess.get_fsspec_https_session()
    returns a pre-built fsspec filesystem; open_https must accept it via
    fs= instead of building its own basic-auth filesystem (Earthdata cloud
    granules need the session route). Verified offline with a local fs."""
    import fsspec
    path, _ = nisar_dhdh_test_granule
    fs = fsspec.filesystem("file")
    reader = NisarGcovReader.open_https(path, band="L", fs=fs)
    try:
        assert reader.granule_id == "NISAR_L2_GCOV_TEST_DHDH"
        assert reader.shape[0] > 0 and reader.shape[1] > 0
    finally:
        reader.close()


def test_stream_granule_slice_passes_fs_through(nisar_dhdh_test_granule):
    """stream_granule_slice must forward fs= (telemetry path, never raises)."""
    import fsspec
    path, meta = nisar_dhdh_test_granule
    fs = fsspec.filesystem("file")
    bbox = (meta["x"][10], meta["y"][-10], meta["x"][-10], meta["y"][10])
    tel = stream_granule_slice(path, bbox, band="L", fs=fs)
    assert tel["status"] == "OK"
    assert tel["granule_id"] == "NISAR_L2_GCOV_TEST_DHDH"
    assert tel["slice_shape"][0] > 0
