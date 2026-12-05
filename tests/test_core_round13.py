"""Round-13 tests -- cross-frame UTM co-registration (coreg.py).

Rounds 10-12 could only compare an L and an S product that came from the same
frame.  These tests pin the replacement contract: two grids with different
origins, postings or even CRSs warp onto one common UTM grid, values land in the
right place, and missing data stays NaN rather than becoming 0 dB.
"""
from __future__ import annotations

import numpy as np
import pytest

from subterra_sar.ingest.coreg import (GridSpec, coregister_pair, grid_from,
                                      npz_frame, reproject_to_grid)

EPSG = 32642


def _grid(x0, y_top, pix, nx, ny, epsg=EPSG):
    return GridSpec(epsg=epsg, x0=x0, y_top=y_top, pixel_m=pix, nx=nx, ny=ny)


def _ramp(grid, dx=1.0, dy=0.5):
    rows, cols = np.mgrid[0:grid.ny, 0:grid.nx]
    return dx * cols + dy * rows


def test_same_grid_is_identity():
    g = _grid(600000.0, 3000000.0, 20.0, 40, 30)
    a = _ramp(g)
    out = reproject_to_grid(a, g, g)
    assert np.allclose(out, a, atol=1e-6)


def test_shifted_origin_lands_in_the_right_place():
    src = _grid(600000.0, 3000000.0, 20.0, 40, 30)
    a = _ramp(src)
    # destination starts 100 m east and 40 m south => src index (2, 5)
    dst = _grid(600100.0, 2999960.0, 20.0, 30, 20)
    out = reproject_to_grid(a, src, dst, resampling="bilinear")
    assert abs(out[0, 0] - a[2, 5]) < 1e-6


def test_missing_data_stays_nan_not_zero():
    src = _grid(600000.0, 3000000.0, 20.0, 20, 20)
    a = np.ones((20, 20))
    a[:, :10] = np.nan
    out = reproject_to_grid(a, src, src)
    assert np.isnan(out[0, :10]).all()
    assert np.allclose(out[:, 10:], 1.0, atol=1e-6)


def test_destination_outside_source_is_nan():
    src = _grid(600000.0, 3000000.0, 20.0, 20, 20)
    a = np.ones((20, 20))
    dst = _grid(900000.0, 3000000.0, 20.0, 10, 10)
    out = reproject_to_grid(a, src, dst)
    assert np.isnan(out).all()


def test_different_posting_is_resampled():
    src = _grid(600000.0, 3000000.0, 10.0, 40, 40)
    a = _ramp(src)
    dst = _grid(600000.0, 3000000.0, 20.0, 20, 20)
    out = reproject_to_grid(a, src, dst)
    assert out.shape == (20, 20)
    assert abs(out[0, 0] - a[0, 0]) < 2.0      # bilinear over a 2 px cell
    assert out[-1, -1] > out[0, 0]             # ramp preserved


def test_grid_from_reads_an_npz_style_grid():
    x = np.arange(10) * 20.0 + 600000.0
    y = 3000000.0 - np.arange(8) * 20.0
    g = grid_from({"x": x, "y": y, "epsg": np.int64(EPSG)})
    assert g.pixel_m == 20.0 and g.nx == 10 and g.ny == 8
    assert g.x0 == pytest.approx(600000.0 - 10.0)
    assert g.y_top == pytest.approx(3000000.0 + 10.0)


def test_npz_frame_token_from_filename_or_granule_id():
    assert npz_frame("/a/NISAR_L2_PR_GCOV_034_063_D_075_4005_DHDH_A_x.npz") \
        == "063_D_075"
    assert npz_frame("plain.npz") is None
    # our own renamed subtiles only carry the frame inside granule_id
    assert npz_frame("kolayat_012_A_016_20261118_L_subtile.npz",
                     granule_id="NISAR_L2_PR_GCOV_036_012_A_016_4005_"
                                "DHDH_A_20261118T002916") == "012_A_016"
    assert npz_frame("kolayat_subtile.npz", granule_id=None) is None


def test_unknown_frame_is_reported_not_assumed(tmp_path):
    """R13M1: an unparseable frame must be UNKNOWN, never 'same frame'."""
    x = 600000.0 + np.arange(12) * 20.0
    y = 3000000.0 - np.arange(12) * 20.0
    arr = np.ones((12, 12))
    p = tmp_path / "renamed_subtile.npz"
    np.savez_compressed(p, HH=arr, HV=arr * 0.1, x=x, y=y,
                        epsg=np.int64(EPSG))
    grid, lch, sch, tel = coregister_pair(p, p)
    assert tel["cross_frame"] is None
    assert tel["l_frame"] is None and tel["s_frame"] is None
    assert tel["valid_fraction"]["shared"] > 0.5


def test_cross_frame_pair_flags_and_shares_channels(tmp_path):
    # L on one grid, S on a shifted grid: the pair must be flagged cross-frame
    # and both channels must end up on ONE destination grid
    from subterra_sar.ingest.asf_stream import NisarGcovReader  # noqa: F401

    def _npz(name, frame, x0, ytop, value, nx=24, ny=20):
        x = x0 + np.arange(nx) * 20.0
        y = ytop - np.arange(ny) * 20.0
        arr = np.full((ny, nx), value)
        p = tmp_path / f"NISAR_L2_PR_GCOV_034_{frame}_4005_DHDH_A_20260101T000000_x.npz"
        np.savez_compressed(p, HH=arr, HV=arr * 0.1, x=x, y=y,
                            epsg=np.int64(EPSG))
        return p

    l = _npz("l", "063_D_075", 600000.0, 3000000.0, 0.5)
    s = _npz("s", "113_A_015", 600100.0, 2999960.0, 0.2)
    grid, lch, sch, tel = coregister_pair(l, s)
    assert tel["cross_frame"] is True
    assert tel["l_frame"] == "063_D_075" and tel["s_frame"] == "113_A_015"
    assert set(tel["shared_channels"]) == {"HH", "HV"}
    assert lch["HH"].shape == (grid.ny, grid.nx) == sch["HH"].shape
    assert tel["valid_fraction"]["shared"] > 0.5
