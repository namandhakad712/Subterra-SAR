"""Real auxiliary data for the live Gate 1-3 context (Agent 1 ingest side).

All fetchers are best-effort with exact telemetry and never raise; a failed
fetch returns (None, telemetry) and the gate records the substitution:

  * fetch_precip_7d_mm      -- Open-Meteo ERA5 archive (no key required)
  * fetch_copernicus_slope   -- Copernicus DEM GLO-30 open AWS bucket (COGs,
                               windowed reads via /vsicurl, no full download)
  * fetch_osm_lines         -- Overpass API OSM vectors (mirror fallbacks)
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import numpy as np

OPEN_METEO_URL = "https://archive-api.open-meteo.com/v1/archive"
GLO30_URL = ("https://copernicus-dem-30m.s3.amazonaws.com/"
             "Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM/"
             "Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif")
OVERPASS_MIRRORS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
)


def _utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
def fetch_precip_7d_mm(lat, lon, end_date_iso, timeout=30):
    """7-day precipitation total (mm) from the Open-Meteo ERA5 archive.

    Returns (value_mm_or_None, telemetry). Null days are summed as 0.0 and
    the substitution is recorded in telemetry (never silently).
    """
    tel = {"source": "open-meteo-era5-archive", "url": OPEN_METEO_URL,
           "lat": round(float(lat), 4), "lon": round(float(lon), 4),
           "utc": _utc_now(), "status": "OK", "error": None}
    try:
        end = datetime.strptime(str(end_date_iso)[:10], "%Y-%m-%d").date()
        start = end - timedelta(days=7)
        params = {"latitude": round(float(lat), 4),
                  "longitude": round(float(lon), 4),
                  "start_date": start.isoformat(),
                  "end_date": end.isoformat(),
                  "daily": "precipitation_sum", "timezone": "UTC"}
        tel["params"] = params
        import requests
        resp = requests.get(OPEN_METEO_URL, params=params, timeout=timeout)
        tel["http_status"] = resp.status_code
        resp.raise_for_status()
        vals = resp.json().get("daily", {}).get("precipitation_sum", [])
        if not vals:
            raise ValueError("empty daily precipitation_sum")
        n_missing = sum(1 for v in vals if v is None)
        total = float(sum(v or 0.0 for v in vals))
        tel.update({"daily_mm": [None if v is None else float(v) for v in vals],
                    "n_days": len(vals), "n_missing_days": n_missing,
                    "missing_days_filled_with_zero": n_missing})
        return total, tel
    except Exception as exc:  # noqa: BLE001
        tel["status"] = "FAILED"
        tel["error"] = f"{type(exc).__name__}: {exc}"
        return None, tel


# ---------------------------------------------------------------------------
def _glo30_tile_name(lat, lon):
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    return GLO30_URL.format(ns=ns, lat=abs(int(lat)), ew=ew, lon=abs(int(lon)))


def fetch_copernicus_slope(bbox, grid_epsg, x, y, buffer_deg=0.05,
                           pixel_deg=1.0 / 3600.0):
    """Real Copernicus DEM GLO-30 slope (deg) on the granule 20 m grid.

    Windowed COG reads via /vsicurl (byte-range; no full-tile download),
    bilinear resampling onto the target grid, central-difference slope.
    Returns (slope_ndarray_or_None, telemetry).
    """
    tel = {"source": "copernicus-dem-glo-30 (AWS open data, windowed COG)",
           "utc": _utc_now(), "status": "OK", "error": None,
           "tiles": [], "grid_epsg": int(grid_epsg)}
    try:
        import rasterio
        from rasterio.windows import from_bounds
        from scipy.ndimage import map_coordinates
        from pyproj import Transformer

        lon_lo = int(np.floor(bbox[0] - buffer_deg))
        lon_hi = int(np.floor(bbox[2] + buffer_deg))
        lat_lo = int(np.floor(bbox[1] - buffer_deg))
        lat_hi = int(np.floor(bbox[3] + buffer_deg))
        lons = list(range(lon_lo, lon_hi + 1))
        lats = list(range(lat_lo, lat_hi + 1))

        master_lon0, master_lat1 = float(min(lons)), float(max(lats) + 1)
        ncol = len(lons) * 3600
        nrow = len(lats) * 3600
        mosaic = np.full((nrow, ncol), np.nan, dtype=np.float32)

        for lat in lats:
            for lon in lons:
                url = _glo30_tile_name(lat, lon)
                wlon = max(bbox[0] - buffer_deg, float(lon))
                wlat = max(bbox[1] - buffer_deg, float(lat))
                wlon2 = min(bbox[2] + buffer_deg, float(lon) + 1.0)
                wlat2 = min(bbox[3] + buffer_deg, float(lat) + 1.0)
                if wlon2 <= wlon or wlat2 <= wlat:
                    continue
                with rasterio.open(f"/vsicurl/{url}") as src:
                    win = from_bounds(wlon, wlat, wlon2, wlat2, src.transform)
                    data = src.read(1, window=win).astype(np.float32)
                    nodata = src.nodata
                if nodata is not None:
                    data[data == nodata] = np.nan
                r0 = int((master_lat1 - (lat + 1)) * 3600 + win.row_off)
                c0 = int((lon - master_lon0) * 3600 + win.col_off)
                h, w = data.shape
                mosaic[r0:r0 + h, c0:c0 + w] = data
                tel["tiles"].append(url.rsplit("/", 2)[-2])

        tr = Transformer.from_crs(int(grid_epsg), 4326, always_xy=True)
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        xx, yy = np.meshgrid(x, y)
        lon_g, lat_g = tr.transform(xx, yy)
        col_f = (lon_g - master_lon0) / pixel_deg
        row_f = (master_lat1 - lat_g) / pixel_deg
        elev = map_coordinates(mosaic, [row_f, col_f], order=1,
                               mode="nearest")
        n_nan = int(np.isnan(elev).sum())
        if n_nan == elev.size:
            raise ValueError("DEM sampling produced 100% NaN (bbox outside "
                             "GLO-30 coverage?)")
        elev = np.nan_to_num(elev, nan=float(np.nanmedian(elev)))
        dx = float(np.median(np.diff(x))) if x.size > 1 else 20.0
        dy = float(abs(np.median(np.diff(y)))) if y.size > 1 else 20.0
        dzdx = np.gradient(elev, dx, axis=1)
        dzdy = np.gradient(elev, dy, axis=0)
        slope = np.degrees(np.arctan(np.hypot(dzdx, dzdy))).astype(np.float32)
        tel.update({"n_nan_filled": n_nan, "mean_slope_deg": round(float(slope.mean()), 3),
                    "max_slope_deg": round(float(slope.max()), 3),
                    "shape": list(slope.shape)})
        return slope, tel
    except Exception as exc:  # noqa: BLE001
        tel["status"] = "FAILED"
        tel["error"] = f"{type(exc).__name__}: {exc}"
        return None, tel


# ---------------------------------------------------------------------------
def fetch_osm_lines(bbox, grid_epsg, timeout=25):
    """Anthropogenic vector cross-check lines (OSM) in the granule CRS.

    Queries highways / railways / canals / pipelines inside the bbox from
    Overpass (3 mirrors). Returns (list[shapely.LineString], telemetry).
    """
    tel = {"source": "osm-overpass", "utc": _utc_now(), "status": "OK",
           "error": None, "mirrors_tried": [], "n_elements": 0,
           "n_lines": 0}
    s, w, n, e = (f"{bbox[1]:.5f}", f"{bbox[0]:.5f}",
                  f"{bbox[3]:.5f}", f"{bbox[2]:.5f}")
    query = (f'[out:json][timeout:20];(way["highway"]({s},{w},{n},{e});'
             f'way["railway"]({s},{w},{n},{e});'
             f'way["waterway"="canal"]({s},{w},{n},{e});'
             f'way["pipeline"]({s},{w},{n},{e}););out geom;')
    try:
        import requests
        from shapely.geometry import LineString
        from pyproj import Transformer

        data = None
        for mirror in OVERPASS_MIRRORS:
            tel["mirrors_tried"].append(mirror)
            try:
                resp = requests.post(mirror, data={"data": query},
                                     timeout=timeout)
                if resp.status_code == 200:
                    data = resp.json()
                    break
            except Exception:  # noqa: BLE001
                continue
        if data is None:
            raise RuntimeError("all Overpass mirrors failed/unreachable")

        tr = Transformer.from_crs(4326, int(grid_epsg), always_xy=True)
        lines = []
        for el in data.get("elements", []):
            geom = el.get("geometry") or []
            if len(geom) < 2:
                continue
            lons = [p["lon"] for p in geom]
            lats = [p["lat"] for p in geom]
            xs, ys = tr.transform(lons, lats)
            lines.append(LineString(list(zip(xs, ys))))
        tel["n_elements"] = len(data.get("elements", []))
        tel["n_lines"] = len(lines)
        return lines, tel
    except Exception as exc:  # noqa: BLE001
        tel["status"] = "FAILED"
        tel["error"] = f"{type(exc).__name__}: {exc}"
        return [], tel


# ------------------------------------------------- round-9 directive item 4
# Multi-year MAX Sentinel-2 NDVI farm mask.  Single-date NDVI misses
# fallow agricultural blocks that are bare on the acquisition date; the
# 3-year pixel-wise MAX catches any crop cycle, so irrigated/fallow farm
# blocks (and their walls/canals) are masked deterministically at
# max_ndvi > 0.18 (round-9 directive: "3-year maximum Sentinel-2 NDVI >
# 0.18, not single-date NDVI").
EARTH_SEARCH_STAC = "https://earth-search.aws.element84.com/v1/search"
FARM_NDVI_MAX_THRESHOLD = 0.18
_NDVI_EPS = 1e-12


def ndvi_from_bands(red, nir):
    """NDVI = (NIR - RED) / (NIR + RED) (nan-safe elementwise)."""
    r = np.asarray(red, dtype=np.float64)
    n = np.asarray(nir, dtype=np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (n - r) / (n + r + _NDVI_EPS)


def ndvi_multiyear_max(bands_list):
    """Pixel-wise MAX NDVI over a list of (red, nir) date grids.

    Returns None when the list is empty (honest UNAVAILABLE downstream).
    """
    if not bands_list:
        return None
    out = None
    for red, nir in bands_list:
        nd = ndvi_from_bands(red, nir)
        nd = np.where(np.isfinite(nd), nd, -1.0)
        out = nd if out is None else np.maximum(out, nd)
    return out


def _default_stac_search(bbox, year, limit, timeout=30):
    """Anonymous Element84 earth-search STAC query (Sentinel-2 L2A COGs).

    Returns a list of {"id", "datetime", "red", "nir"} asset-URL dicts,
    least-cloudy first (the STAC sort order).
    """
    import json
    import urllib.request

    body = json.dumps({
        "collections": ["sentinel-2-l2a"],
        "bbox": [float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])],
        "datetime": f"{year}-01-01T00:00:00Z/{year}-12-31T23:59:59Z",
        "limit": int(limit),
        "query": {"eo:cloud_cover": {"lt": 20}},
        "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}],
    }).encode()
    req = urllib.request.Request(
        EARTH_SEARCH_STAC, data=body, method="POST",
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode())
    items = []
    for feat in data.get("features", []):
        assets = feat.get("assets", {})
        red = (assets.get("red") or {}).get("href")
        nir = (assets.get("nir08") or assets.get("nir") or {}).get("href")
        if red and nir:
            items.append({"id": feat.get("id"),
                          "datetime": feat.get("properties", {}).get("datetime"),
                          "red": red, "nir": nir})
    return items


def _read_ndvi_asset(item, bbox_utm, epsg, out_shape, timeout=60):
    """Windowed B04/B08 read reprojected onto the mission grid.

    Returns (red, nir) float arrays of out_shape, or raises (caller
    degrades that date to unavailable).
    """
    from rasterio import windows
    from rasterio.transform import from_bounds
    from rasterio.vrt import WarpedVRT
    from rasterio.warp import Resampling, reproject

    from pyproj import Transformer
    _ = Transformer  # corners are not needed: the WarpedVRT below reprojects
    # round-10c fix: this previously unpacked Transformer.transform()'s two
    # arrays into four scalars, raising ValueError on EVERY date, so the NDVI
    # product was never produced. The VRT reprojection needs no lon/lat corners.
    dst_transform = from_bounds(
        bbox_utm[0], bbox_utm[1], bbox_utm[2], bbox_utm[3],
        out_shape[1], out_shape[0])

    def _grab(url):
        with rasterio_open(url) as src:
            with WarpedVRT(src, crs=f"EPSG:{int(epsg)}",
                           transform=dst_transform,
                           width=out_shape[1], height=out_shape[0],
                           resampling=Resampling.bilinear) as vrt:
                return vrt.read(1).astype(np.float64)

    return _grab(item["red"]), _grab(item["nir"])


def rasterio_open(url):
    """Lazy import wrapper (kept module-level for test monkeypatching)."""
    import rasterio
    return rasterio.open(f"/vsicurl/{url}")


def fetch_ndvi_multiyear_max(bbox_utm, epsg, out_shape,
                             years=(2024, 2025, 2026),
                             max_items_per_year=4,
                             item_fetch=None, asset_reader=None):
    """3-year maximum Sentinel-2 NDVI on the mission grid (best-effort).

    Returns (ndvi_max, telemetry); ndvi_max is None when nothing could be
    read (the caller records Gate 3 UNAVAILABLE honestly).  item_fetch /
    asset_reader are injectable for offline tests.
    """
    item_fetch = item_fetch or _default_stac_search
    asset_reader = asset_reader or _read_ndvi_asset
    tel = {"status": "PENDING",
           "source": ("Element84 earth-search STAC + sentinel-cogs "
                      "(anonymous, no CDSE OAuth)"),
           "years": list(years), "items_per_year": int(max_items_per_year)}
    try:
        from pyproj import Transformer
        tr = Transformer.from_crs(int(epsg), 4326, always_xy=True)
        # round-10c fix: transform() returns (xs, ys) -- two arrays, not four
        # scalars. The old unpack raised "not enough values to unpack", so the
        # 3-year-max NDVI was ALWAYS UNAVAILABLE and Gate 3 silently lost its
        # farm mask (recorded as INCOMPLETE_INPUTS).
        lons = [bbox_utm[0], bbox_utm[0], bbox_utm[2], bbox_utm[2]]
        lats = [bbox_utm[1], bbox_utm[3], bbox_utm[1], bbox_utm[3]]
        txs, tys = tr.transform(lons, lats)
        bbox_lonlat = [min(txs), min(tys), max(txs), max(tys)]

        bands, used = [], []
        for year in years:
            items = item_fetch(bbox_lonlat, year, max_items_per_year)
            tel.setdefault("items_found", {})[str(year)] = len(items)
            for item in items:
                try:
                    red, nir = asset_reader(item, bbox_utm, epsg, out_shape)
                    bands.append((red, nir))
                    used.append({"id": item.get("id"),
                                 "datetime": item.get("datetime")})
                except Exception as exc:  # noqa: BLE001
                    tel.setdefault("read_errors", []).append(
                        f"{item.get('id')}: {type(exc).__name__}")
        tel["dates_used"] = used
        mx = ndvi_multiyear_max(bands)
        if mx is None:
            tel["status"] = "UNAVAILABLE"
            tel["note"] = "no Sentinel-2 items readable for the bbox/years"
            return None, tel
        tel["status"] = "OK"
        tel["n_dates"] = len(used)
        tel["max_ndvi_p99"] = round(float(np.nanpercentile(mx, 99)), 4)
        tel["farm_fraction_gt_0p18"] = round(
            float((mx > FARM_NDVI_MAX_THRESHOLD).mean()), 5)
        return mx, tel
    except Exception as exc:  # noqa: BLE001
        tel["status"] = "UNAVAILABLE"
        tel["error"] = f"{type(exc).__name__}: {exc}"
        return None, tel
