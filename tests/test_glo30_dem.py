"""GLO-30 DEM ingestion tests -- TDD (Gate 2.5 live wiring, course doc s5a).

The Copernicus GLO-30 tiles are public on AWS S3
(s3://copernicus-dem-30m, anonymous access; verified layout 2026-11-30:
flat tile-folder keys, NO release prefix:
Copernicus_DSM_COG_10_N27_00_E070_00_DEM/Copernicus_DSM_COG_10_N27_00_E070_00_DEM.tif).
These tests pin tile naming, bbox tiling, the injected-reader mosaic +
EPSG:4326 -> UTM reprojection, and the orientation-field glue. Network
access is NEVER required: readers are injected.
"""
import numpy as np
import pytest

from subterra_sar.ingest.glo30 import (
    glo30_tile_name,
    glo30_tiles_for_bbox,
    fetch_glo30_utm,
    orientation_field_from_glo30,
)

COURSE_BBOX = [70.05, 26.98, 70.55, 27.43]   # docs/paleochannel_course.md s3


def test_tile_naming_north_east():
    assert glo30_tile_name(27, 70) == \
        "Copernicus_DSM_COG_10_N27_00_E070_00_DEM"
    assert glo30_tile_name(26, 71) == \
        "Copernicus_DSM_COG_10_N26_00_E071_00_DEM"


def test_tiles_for_course_bbox():
    tiles = glo30_tiles_for_bbox(COURSE_BBOX)
    assert tiles == ["Copernicus_DSM_COG_10_N26_00_E070_00_DEM",
                     "Copernicus_DSM_COG_10_N27_00_E070_00_DEM"]


def test_tiles_for_full_aoi_bbox():
    tiles = glo30_tiles_for_bbox([70.35, 26.65, 71.15, 27.35])
    assert "Copernicus_DSM_COG_10_N26_00_E070_00_DEM" in tiles
    assert "Copernicus_DSM_COG_10_N26_00_E071_00_DEM" in tiles
    assert "Copernicus_DSM_COG_10_N27_00_E070_00_DEM" in tiles
    assert "Copernicus_DSM_COG_10_N27_00_E071_00_DEM" in tiles
    assert len(tiles) == 4


class _FakeGLO30:
    """In-memory synthetic GLO-30 tile reader (EPSG:4326, ~30 arc-sec-m).

    Renders a smooth NE-SW dune field so the mosaic + reprojection +
    orientation chain is exercised end-to-end without network access.
    """

    def __init__(self, lam_m=600.0, height_m=12.0, noise_m=0.24, seed=7):
        self.lam, self.h, self.noise, self.seed = lam_m, height_m, noise_m, seed

    def __call__(self, tile):
        n = int(tile.split("_")[4][1:])       # "N26" -> 26
        e = int(tile.split("_")[6][1:])       # "E070" -> 70
        rng = np.random.default_rng(self.seed + n * 100 + e)
        # 3600 px per degree: 0.0002778 deg ~= 30 m posting (real GLO-30 COG)
        px = 0.0002777778
        size = 3600
        # north-up rows: row 0 at the tile's NORTH edge
        lat = (n + 1.0 - (np.arange(size) + 0.5) * px)[:, None]
        lon = (e + (np.arange(size) + 0.5) * px)[None, :]
        mlat = 111132.0 * (lat - n)          # metres north of tile edge
        mlon = 111320.0 * np.cos(np.deg2rad(n)) * (lon - e)
        a = np.deg2rad(45.0)                 # dune crests NE-SW
        phase = 2 * np.pi * (mlon * np.cos(a) - mlat * np.sin(a)) / self.lam
        z = self.h * np.sin(phase) + rng.normal(0, self.noise, phase.shape)
        return {
            "array": z.astype(np.float32),
            "bounds": (e, n, e + 1.0, n + 1.0),     # left, bottom, right, top
            "crs": "EPSG:4326",
            "res_deg": px,
        }


def test_fetch_glo30_utm_mosaic_and_reproject():
    reader = _FakeGLO30()
    dem, meta = fetch_glo30_utm(COURSE_BBOX, reader=reader,
                                dst_epsg=32642, dst_res_m=30.0)
    assert dem.shape[0] >= 1600 and dem.shape[1] >= 1600   # >=50 km @ 30 m
    assert np.isfinite(dem).mean() > 0.95
    assert meta["epsg"] == 32642
    assert abs(meta["pixel_m"] - 30.0) < 0.5
    # UTM extent covers the course window (70.05-70.55E, 26.98-27.43N)
    assert meta["x0"] < 603_800 and meta["x1"] > 653_500
    assert meta["y_top"] > 3_034_000 and meta["y1"] < 2_984_700


def test_orientation_field_from_glo30_recovers_crests():
    reader = _FakeGLO30()
    fld = orientation_field_from_glo30(COURSE_BBOX, reader=reader,
                                       dst_epsg=32642, dst_res_m=30.0)
    mid = fld.valid[fld.shape[0] // 3: 2 * fld.shape[0] // 3,
                    fld.shape[1] // 3: 2 * fld.shape[1] // 3]
    assert mid.mean() > 0.5
    az = np.nanmedian(fld.azimuth_deg[fld.shape[0] // 3: 2 * fld.shape[0] // 3,
                                      fld.shape[1] // 3: 2 * fld.shape[1] // 3])
    from subterra_sar.discovery.dune_orientation import axial_diff_deg
    assert axial_diff_deg(az, 45.0) < 8.0
    assert fld.wavelength_m is not None
    assert abs(fld.wavelength_m - 600.0) / 600.0 < 0.25


def test_fetch_records_tile_telemetry():
    reader = _FakeGLO30()
    _, meta = fetch_glo30_utm(COURSE_BBOX, reader=reader,
                              dst_epsg=32642, dst_res_m=30.0)
    assert meta["tiles"] == ["Copernicus_DSM_COG_10_N26_00_E070_00_DEM",
                             "Copernicus_DSM_COG_10_N27_00_E070_00_DEM"]
    assert meta["source"] == "s3://copernicus-dem-30m (anonymous)"
