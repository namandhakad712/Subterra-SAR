"""Copernicus GLO-30 DEM ingestion (Gate 2.5 live wiring, course doc s5a).

Public AWS S3 bucket ``s3://copernicus-dem-30m`` (anonymous access,
``AWS_NO_SIGN_REQUEST=YES``).  Verified layout 2026-11-30 from the dev
sandbox: FLAT tile-folder keys with NO release prefix, e.g.
``Copernicus_DSM_COG_10_N27_00_E070_00_DEM/Copernicus_DSM_COG_10_N27_00_E070_00_DEM.tif``
(the registry.opendata.aws "2021_1/" release prefix does NOT exist on the
bucket).  Tiles are 3600x3600 float32 COGs, EPSG:4326, ~0.000278 deg
(~30 m) posting.

Provides:
  * :func:`glo30_tile_name` / :func:`glo30_tiles_for_bbox` -- tile naming
    and bbox tiling,
  * :func:`fetch_glo30_utm` -- mosaic the bbox's tiles and reproject to a
    UTM grid at ~30 m (bilinear, nan-aware accumulator; reader injectable
    so every test is offline),
  * :func:`orientation_field_from_glo30` -- the full Gate-2.5 live chain
    entry: fetch -> UTM -> multi-scale GST orientation field
    (``dune_orientation.gradient_structure_tensor`` performs the s5a
    detrend + Gaussian smoothing + coherence/relief validity mask).

Settlement/irrigation masking (s5a item a) is deferred to the live-scan
workflow (needs OSM vectors; sandbox egress to Overpass is blocked).
"""
from __future__ import annotations

import math

import numpy as np

GLO30_BUCKET = "s3://copernicus-dem-30m"
GLO30_SOURCE = "s3://copernicus-dem-30m (anonymous)"


def glo30_tile_name(lat_floor, lon_floor):
    """Tile folder/dataset name for a floored lat/lon across all four hemispheres."""
    la = int(lat_floor)
    lo = int(lon_floor)
    ns = "N" if la >= 0 else "S"
    ew = "E" if lo >= 0 else "W"
    return f"Copernicus_DSM_COG_10_{ns}{abs(la):02d}_00_{ew}{abs(lo):03d}_00_DEM"


def glo30_tiles_for_bbox(bbox):
    """Sorted tile names intersecting a lon/lat bbox [w, s, e, n]."""
    lon0, lat0, lon1, lat1 = (math.floor(float(v)) for v in bbox)
    return sorted(
        glo30_tile_name(la, lo)
        for la in range(lat0, lat1 + 1)
        for lo in range(lon0, lon1 + 1))


def _default_reader(tile):
    """Open one GLO-30 COG over S3 (anonymous) and read band 1."""
    import os

    import rasterio
    os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")
    url = f"{GLO30_BUCKET}/{tile}/{tile}.tif"
    with rasterio.open(url) as src:
        return {
            "array": src.read(1).astype(np.float32),
            "bounds": tuple(src.bounds),
            "crs": str(src.crs),
            "res_deg": None,
        }


def fetch_glo30_utm(bbox, reader=None, dst_epsg=32642, dst_res_m=30.0):
    """Mosaic the bbox's GLO-30 tiles onto a UTM grid at ~dst_res_m.

    Returns (dem, meta) where dem is (H, W) float32 north-up UTM and meta
    carries the georeference (x0 west edge, y_top north edge, y1 south
    edge, pixel_m, epsg, tiles, source).  The reader is injectable
    (offline tests); the default reads the S3 COG anonymously.
    """
    from pyproj import Transformer
    from rasterio.transform import from_bounds
    from rasterio.warp import Resampling, reproject

    reader = reader or _default_reader
    tiles = glo30_tiles_for_bbox(bbox)
    if not tiles:
        raise ValueError(f"bbox {bbox} yields no GLO-30 tiles")

    tr = Transformer.from_crs("EPSG:4326", f"EPSG:{dst_epsg}", always_xy=True)
    lons = [bbox[0], bbox[0], bbox[2], bbox[2]]
    lats = [bbox[1], bbox[3], bbox[1], bbox[3]]
    xs, ys = tr.transform(lons, lats)
    xmin, xmax = float(min(xs)), float(max(xs))
    ymin, ymax = float(min(ys)), float(max(ys))
    width = max(8, int(math.ceil((xmax - xmin) / dst_res_m)))
    height = max(8, int(math.ceil((ymax - ymin) / dst_res_m)))
    dst_transform = from_bounds(xmin, ymin, xmax, ymax, width, height)

    acc = np.zeros((height, width), np.float64)
    cnt = np.zeros((height, width), np.float64)
    for tile in tiles:
        t = reader(tile)
        arr = np.asarray(t["array"], np.float32)
        src_transform = from_bounds(
            *t["bounds"], width=arr.shape[1], height=arr.shape[0])
        tmp = np.full((height, width), np.nan, np.float64)
        reproject(
            source=arr,
            destination=tmp,
            src_transform=src_transform,
            src_crs=t["crs"],
            dst_transform=dst_transform,
            dst_crs=f"EPSG:{dst_epsg}",
            src_nodata=np.nan,
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
        )
        valid = np.isfinite(tmp)
        acc = np.where(valid, acc + np.nan_to_num(tmp), acc)
        cnt += valid.astype(np.float64)

    dem = np.where(cnt > 0, acc / np.maximum(cnt, 1e-12), np.nan) \
        .astype(np.float32)
    pixel_m = (xmax - xmin) / width
    meta = {
        "epsg": int(dst_epsg),
        "pixel_m": round(float(pixel_m), 4),
        "x0": round(xmin, 2),
        "y_top": round(ymax, 2),
        "y1": round(ymin, 2),
        "x1": round(xmax, 2),
        "shape": [int(height), int(width)],
        "tiles": tiles,
        "source": GLO30_SOURCE,
    }
    return dem, meta


def orientation_field_from_glo30(bbox, reader=None, dst_epsg=32642,
                                 dst_res_m=30.0, **gst_kwargs):
    """Fetch GLO-30 over the bbox and build the Gate-2.5 orientation field.

    The multi-scale GST (gradient_structure_tensor) applies the s5a
    preprocessing: regional detrend (~17.5 km), Gaussian smoothing at
    sigma_g ~45 m, multi-scale integration windows 500/1000/2000/4000 m
    with per-pixel maximum-coherence scale selection, coherence >= 0.15
    and relief >= 5 m validity.
    """
    from ..discovery.dune_orientation import gradient_structure_tensor

    dem, meta = fetch_glo30_utm(bbox, reader=reader, dst_epsg=dst_epsg,
                                dst_res_m=dst_res_m)
    return gradient_structure_tensor(
        dem, pixel_m=meta["pixel_m"], x0=meta["x0"], y0=meta["y_top"],
        **gst_kwargs)


__all__ = [
    "glo30_tile_name", "glo30_tiles_for_bbox", "fetch_glo30_utm",
    "orientation_field_from_glo30", "GLO30_BUCKET", "GLO30_SOURCE",
]


# ------------------------------------------- round-9 directive item 4 masks
def elevation_band_mask(dem_m, min_m=None, max_m=None):
    """True where the GLO-30 elevation lies inside [min_m, max_m] (metres).

    Round-9 sand-basin / mudflat masks (directive item 4):
      * Thar sand-basin: keep the sand-buried lowland (75-150 m; the
        exposed eastern Jaisalmer limestone plateau > 150 m is masked
        out so mining focuses strictly on the sand sheet),
      * Kutch: mask open tidal mudflats below 3 m elevation.
    NaN-safe: non-finite DEM pixels are OUTSIDE the band.
    """
    d = np.asarray(dem_m, dtype=np.float64)
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(d)
        if min_m is not None:
            ok &= (d >= float(min_m))
        if max_m is not None:
            ok &= (d <= float(max_m))
    return ok


def glo30_elevation_on_grid(bbox, x, y, epsg, reader=None):
    """GLO-30 elevation sampled onto the 20 m mission grid (x, y axes).

    Fetches the bbox GLO-30 mosaic in ``epsg`` (30 m) and bilinearly
    samples it onto the given axis centres (x: easting, y: northing --
    DESCENDING, raster row order).  Returns (dem, telemetry) with NaN
    outside the DEM coverage; the reader is injectable for offline tests.
    """
    from scipy.interpolate import RegularGridInterpolator

    dem, meta = fetch_glo30_utm(bbox, reader=reader, dst_epsg=int(epsg),
                                dst_res_m=30.0)
    xs = np.asarray(x, dtype=np.float64)
    ys = np.asarray(y, dtype=np.float64)
    gx = meta["x0"] + (np.arange(dem.shape[1]) + 0.5) * meta["pixel_m"]
    gy = meta["y_top"] - (np.arange(dem.shape[0]) + 0.5) * meta["pixel_m"]
    interp = RegularGridInterpolator(
        (gy[::-1], gx), dem[::-1, :], bounds_error=False, fill_value=np.nan)
    xm, ym = np.meshgrid(xs, ys)
    pts = np.stack([ym.ravel(), xm.ravel()], axis=1)
    out = interp(pts).reshape(ys.size, xs.size)
    tel = {
        "source": GLO30_SOURCE,
        "tiles": meta["tiles"],
        "dem_pixel_m": meta["pixel_m"],
        "grid_shape": [int(ys.size), int(xs.size)],
        "valid_fraction": round(float(np.isfinite(out).mean()), 4),
    }
    return out.astype(np.float32), tel
