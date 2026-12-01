"""Parallel chunk reader tests (offline; local HDF5 files only).

Equivalence with h5py's own reader, on files that mimic NISAR GCOV:
gzip(level 1) + shuffle, 512x512 float32 chunks, NaN regions, partial edge
chunks, and a fetch_fn that reads raw bytes from the local file.
"""
from __future__ import annotations

import sys
from pathlib import Path

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.subterra_sar.ingest.parallel_chunk_reader import (  # noqa: E402
    _decode_chunk, parallel_read_bbox, read_dataset_window,
)
from src.subterra_sar.ingest.asf_stream import NisarGcovReader  # noqa: E402


def _make_gcov_file(path, seed=7, nrows=700, ncols=800, nan_region=True):
    """GCOV-like file: HH/HV gzip+shuffle 512x512 float32, EPSG:32642."""
    rng = np.random.default_rng(seed)
    hh = rng.gamma(16.0, 1.0 / 16.0, (nrows, ncols)) * 0.03
    hv = rng.gamma(16.0, 1.0 / 16.0, (nrows, ncols)) * 0.0015
    if nan_region:
        hh[:40, :40] = np.nan
        hv[:40, :40] = np.nan
    x = 330000.0 + 5.0 + np.arange(ncols) * 10.0
    y = 3240000.0 + 5.0 + np.arange(nrows)[::-1] * 10.0
    with h5py.File(path, "w") as f:
        g = f.create_group("/science/LSAR/GCOV/grids/frequencyA")
        for name, arr in (("HHHH", hh), ("HVHV", hv)):
            g.create_dataset(name, data=arr.astype(np.float32),
                             chunks=(512, 512), compression="gzip",
                             compression_opts=1, shuffle=True)
        g.create_dataset("xCoordinates", data=x)
        g.create_dataset("yCoordinates", data=y)
        g.create_dataset("projection", data=32642)
        f.create_dataset("/science/LSAR/identification/granuleId",
                         data=np.bytes_("NISAR_L2_PR_GCOV_TESTPAR_A_F"))
    return hh, hv, x, y


def _local_fetch(path):
    def fetch(ranges):
        out = []
        with open(path, "rb") as fh:
            for off, ln in ranges:
                fh.seek(off)
                out.append(fh.read(ln))
        return out
    return fetch


def test_parallel_reader_matches_h5py(tmp_path):
    p = tmp_path / "g.h5"
    hh, hv, x, y = _make_gcov_file(p)
    reader = NisarGcovReader.open_file(p, band="L")
    # window spanning the NaN corner (rows/cols 0..40), chunk edges and
    # the file edge (rows 0..300, cols 0..250 -> partial chunks)
    win = (330000.0, 3244000.0, 332500.0, 3247000.0)
    ref = reader.read_bbox(win)
    par = parallel_read_bbox(reader, win, url="file://" + str(p),
                             fetch_ranges=_local_fetch(p))
    assert par["HH"].shape == ref["HH"].shape
    np.testing.assert_array_equal(par["HH"], ref["HH"])
    np.testing.assert_array_equal(par["HV"], ref["HV"])
    assert np.isnan(par["HH"][:5, :5]).all()  # NaN region preserved
    assert not np.isnan(par["HH"][-5:, -5:]).any()
    assert par["granule_id"] == ref["granule_id"]
    assert par["slice"] == ref["slice"]
    reader.close()


def test_parallel_reader_single_chunk_interior(tmp_path):
    p = tmp_path / "g.h5"
    _make_gcov_file(p, seed=9)
    reader = NisarGcovReader.open_file(p, band="L")
    ref = reader.read_bbox((333600.0, 3243000.0, 333800.0, 3243200.0))
    par = parallel_read_bbox(reader, (333600.0, 3243000.0, 333800.0,
                                      3243200.0),
                             url="file://" + str(p),
                             fetch_ranges=_local_fetch(p))
    np.testing.assert_array_equal(par["HH"], ref["HH"])
    reader.close()


def test_decode_chunk_uncompressed_and_shuffled():
    arr = np.arange(32, dtype="<f4")
    raw = arr.tobytes()
    # no filters configured: pipeline-aware decode is a passthrough
    out = _decode_chunk(raw, filter_mask=0, dtype="<f4", filter_ids=[])
    np.testing.assert_array_equal(out, arr)
    import zlib
    shuffled = (np.frombuffer(raw, dtype=np.uint8).reshape(32, 4).T
                .tobytes())
    gz = zlib.compress(shuffled, 1)
    # pipeline [shuffle, deflate] = [2, 1] (NISAR GCOV order)
    out2 = _decode_chunk(gz, filter_mask=0, dtype="<f4", filter_ids=[2, 1])
    np.testing.assert_array_equal(out2, arr)
    # shuffle disabled for this chunk (mask bit 0 set) -> deflate only
    out3 = _decode_chunk(zlib.compress(arr.tobytes(), 1), filter_mask=0b01,
                         dtype="<f4", filter_ids=[2, 1])
    np.testing.assert_array_equal(out3, arr)


def test_read_dataset_window_unallocated_fill(tmp_path):
    # sparse file: most chunks never written -> fill value returned
    import h5py
    p = tmp_path / "sparse.h5"
    with h5py.File(p, "w") as f:
        d = f.create_dataset("d", shape=(2048, 2048), dtype="f4",
                             chunks=(512, 512), fillvalue=np.nan)
        d[600:700, 600:700] = 1.5  # allocates only chunk (1, 1)
    with h5py.File(p, "r") as f:
        out = read_dataset_window(f, "d", 0, 1024, 0, 1024,
                                  fetch_ranges=_local_fetch(p))
    assert out.shape == (1024, 1024)
    assert np.isnan(out[:512, :512]).all()  # unallocated chunk (0, 0)
    assert out[600, 600] == pytest.approx(1.5)
    assert np.isnan(out[700, 700])  # fill value in allocated chunk


def test_read_dataset_window_requires_chunks(tmp_path):
    import h5py
    p = tmp_path / "contig.h5"
    with h5py.File(p, "w") as f:
        f.create_dataset("c", data=np.zeros((4, 4), dtype="f4"))
        with pytest.raises(ValueError):
            read_dataset_window(f, "c", 0, 2, 0, 2, fetch_ranges=lambda r: [])
