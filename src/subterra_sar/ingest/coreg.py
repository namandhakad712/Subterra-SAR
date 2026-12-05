"""Round-13: cross-frame UTM co-registration.

Rounds 10-12 required the L and S products to come from the *same* frame, which
made a usable pair vanish whenever the S-band granule sat on a neighbouring
track.  The physical requirement is not "same frame" -- it is "same ground
grid": both products can be warped onto one common UTM grid and compared
pixel-for-pixel.

This module provides that warp (rasterio's GDAL-based `reproject`, bilinear by
default, NaN-aware) plus a grid descriptor, so a Δσ field can be built from an
L granule and an S granule acquired on different frames.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

__all__ = ["GridSpec", "grid_from", "reproject_to_grid", "coregister_pair"]


@dataclass
class GridSpec:
    """A north-up UTM grid: CRS, top-left corner, square posting, shape."""

    epsg: int
    x0: float
    y_top: float
    pixel_m: float
    nx: int
    ny: int
    meta: dict = field(default_factory=dict)

    @property
    def x1(self):
        return self.x0 + self.nx * self.pixel_m

    @property
    def y_bottom(self):
        return self.y_top - self.ny * self.pixel_m

    def transform(self):
        from rasterio.transform import from_origin
        return from_origin(self.x0, self.y_top, self.pixel_m, self.pixel_m)

    def to_dict(self):
        return {"epsg": int(self.epsg), "x0": float(self.x0),
                "y_top": float(self.y_top), "pixel_m": float(self.pixel_m),
                "nx": int(self.nx), "ny": int(self.ny),
                "bounds": [float(self.x0), float(self.y_bottom),
                           float(self.x1), float(self.y_top)]}


def grid_from(npz, epsg=None):
    """Build a GridSpec from a subtile NPZ (x/y vectors + CRS)."""
    x = np.asarray(npz["x"], dtype=float)
    y = np.asarray(npz["y"], dtype=float)
    dx = float(np.median(np.diff(x)))
    dy = float(abs(np.median(np.diff(y))))
    pixel = float(np.median([dx, dy]))
    y_top = float(max(y[0], y[-1])) + 0.5 * dy
    x0 = float(min(x[0], x[-1])) - 0.5 * dx
    return GridSpec(epsg=int(epsg or npz["epsg"]), x0=x0, y_top=y_top,
                    pixel_m=pixel, nx=int(x.size), ny=int(y.size))


def _src_grid(npz):
    return grid_from(npz)


def reproject_to_grid(arr, src, dst, resampling="bilinear"):
    """Warp ``arr`` (on ``src``) onto ``dst``; NaN outside the source footprint.

    Empty destination pixels stay NaN (never 0): a missing value must not be
    read as "0 dB" by the differential, the band-pass or the background match.
    """
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.warp import reproject

    data = np.asarray(arr, dtype=np.float32)
    if data.ndim != 2:
        raise ValueError(f"expected 2-D array, got {data.shape}")

    finite = np.isfinite(data)
    filled = np.where(finite, data, 0.0).astype(np.float32)
    weight = finite.astype(np.float32)

    res = (getattr(Resampling, resampling)
           if isinstance(resampling, str) else resampling)
    src_transform = src.transform()
    dst_transform = dst.transform()
    src_crs = rasterio.crs.CRS.from_epsg(src.epsg)
    dst_crs = rasterio.crs.CRS.from_epsg(dst.epsg)

    num = np.zeros((dst.ny, dst.nx), dtype=np.float32)
    den = np.zeros((dst.ny, dst.nx), dtype=np.float32)
    for source, destination in ((filled, num), (weight, den)):
        reproject(
            source=source, destination=destination,
            src_transform=src_transform, src_crs=src_crs,
            dst_transform=dst_transform, dst_crs=dst_crs,
            resampling=res, init_dest_nodata=False,
            src_nodata=None, dst_nodata=None)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(den > 1e-3, num / np.maximum(den, 1e-6), np.nan)
    return out.astype(np.float64)


def coregister_pair(l_npz_path, s_npz_path, dst=None):
    """Warp an L and an S subtile (any frames) onto one common UTM grid.

    Returns ``(grid, l_channels, s_channels, telemetry)`` where the channel
    dicts carry ``HH``/``HV``/(``VV``) on the destination grid.
    """
    lg = np.load(l_npz_path)
    sg = np.load(s_npz_path)
    grid = dst or grid_from(lg, epsg=lg["epsg"] if "epsg" in lg.files else None)
    l_frame = npz_frame(l_npz_path, granule_id=(lg["granule_id"]
                                                if "granule_id" in lg.files
                                                else None))
    s_frame = npz_frame(s_npz_path, granule_id=(sg["granule_id"]
                                                if "granule_id" in sg.files
                                                else None))
    if l_frame is None or s_frame is None:
        cross = None                       # unknown, never a guess (R13M1)
    else:
        cross = l_frame != s_frame
    out = {"grid": grid.to_dict(),
           "cross_frame": cross,
           "l_frame": l_frame, "s_frame": s_frame,
           "l_epsg": int(lg["epsg"]), "s_epsg": int(sg["epsg"])}
    lch, sch = {}, {}
    for k in ("HH", "HV", "VV"):
        if k in lg.files:
            lch[k] = reproject_to_grid(lg[k], _src_grid(lg), grid)
        if k in sg.files:
            sch[k] = reproject_to_grid(sg[k], _src_grid(sg), grid)
    shared = [k for k in lch if k in sch]
    out["shared_channels"] = shared
    l_valid = float(np.isfinite(next(iter(lch.values()))).mean())
    s_valid = float(np.isfinite(next(iter(sch.values()))).mean())
    if shared:
        both = np.isfinite(lch[shared[0]]) & np.isfinite(sch[shared[0]])
        shared_valid = float(both.mean())
    else:
        shared_valid = 0.0
    out["valid_fraction"] = {"l": round(l_valid, 4), "s": round(s_valid, 4),
                             "shared": round(shared_valid, 4)}
    return grid, lch, sch, out


def npz_frame(path_or_id, granule_id=None):
    """Frame token (e.g. '063_D_075') from a filename or a granule id.

    The granule id stored INSIDE a subtile is authoritative: our own subtiles
    are renamed (``kolayat_012_A_016_..._L_subtile.npz``), so the filename alone
    cannot identify the frame.  Returns None when neither carries a frame token
    -- callers must report UNKNOWN rather than assume same-frame.
    """
    import re
    for text in (granule_id, path_or_id):
        if not text:
            continue
        m = re.search(r"GCOV_\d{3}_(\d{3}_[A-Z]_\d{3})_", str(text))
        if m:
            return m.group(1)
    return None
