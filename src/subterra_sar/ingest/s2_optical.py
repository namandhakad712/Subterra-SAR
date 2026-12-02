"""Agent 4/7 support -- Sentinel-2 optical + SWIR panels for Gate 4 chips.

Round-9 used optical data only as a negative mask (NDVI). Round 10 needs the
POSITIVE paleohydrological signal the blueprint asks for: buried channels are
preferential aquifers, so they perturb surface clay mineralogy and capillary
moisture in the SWIR -- B11 (1610 nm) / B12 (2190 nm) -- even at NDVI < 0.14.

Source: Earth Search (Element 84) STAC `sentinel-2-l2a`, anonymous COG access.
Nothing is fabricated: a band that cannot be read is reported UNAVAILABLE and
the chip draws an explicit placeholder (viz/diagnostic_chips.py).
"""
from __future__ import annotations

import numpy as np

STAC_URL = "https://earth-search.aws.element84.com/v1/search"
S2_ASSETS = {
    "red": "red", "green": "green", "blue": "blue",
    "nir": "nir", "swir16": "swir16", "swir22": "swir22",
}
# Earth Search exposes B11 as `swir16` (1.6 um) and B12 as `swir22` (2.2 um)


def _post(url, body, request_fn, timeout=40):
    if request_fn is not None:
        return request_fn(url, body, timeout)
    import requests
    r = requests.post(url, json=body, timeout=timeout)
    r.raise_for_status()
    return r.json()


def _rfc3339_interval(text):
    """'2026-09-01/2026-12-01' -> RFC3339 interval (Earth Search rejects
    date-only bounds with HTTP 400 'datetime value is invalid')."""
    parts = [p.strip() for p in str(text).split("/") if p.strip()]
    out = []
    for p in parts:
        out.append(p if "T" in p else f"{p}T00:00:00Z")
    return "/".join(out) or None


def _bbox_contains(outer, inner, tol=1e-6):
    if not outer or len(outer) < 4 or len(inner) < 4:
        return False
    return (outer[0] <= inner[0] + tol and outer[1] <= inner[1] + tol
            and outer[2] >= inner[2] - tol and outer[3] >= inner[3] - tol)


def search_s2(bbox, datetime_range, max_cloud=20.0, limit=25,
              request_fn=None, require_contains=True):
    """Least-cloudy Sentinel-2 L2A item covering bbox (WGS84).

    A single UTM tile often INTERSECTS but does not CONTAIN a 50 km window
    built around a tile edge (Thar course window: the northern half lies
    beyond the tile top). Selecting on intersection alone produced chips
    whose optical panels were ~all NaN while telemetry still said "OK"
    (round-10 finding). So candidates must CONTAIN the window when
    require_contains is set; the choice is recorded by the caller.
    """
    body = {
        "collections": ["sentinel-2-l2a"],
        "bbox": [float(v) for v in bbox],
        "datetime": _rfc3339_interval(datetime_range),
        "limit": int(limit),
        "query": {"eo:cloud_cover": {"lt": float(max_cloud)}},
        "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}],
    }
    data = _post(STAC_URL, body, request_fn)
    feats = data.get("features") or []
    if require_contains:
        containing = [f for f in feats
                      if _bbox_contains(f.get("bbox") or [], list(bbox))]
        if containing:
            return containing[0]
    return feats[0] if feats else None


def panel_valid_fraction(arr):
    """Share of finite pixels in a panel (chips must not claim 0%-valid)."""
    a = np.asarray(arr)
    return float(np.isfinite(a).mean()) if a.size else 0.0


def asset_hrefs(item):
    """Map our band names onto the STAC asset hrefs (missing -> omitted)."""
    assets = (item or {}).get("assets") or {}
    out = {}
    for name, key in S2_ASSETS.items():
        href = (assets.get(key) or {}).get("href")
        if href:
            out[name] = href
    return out


def read_band(href, bbox_wgs84, out_shape, resampling="bilinear", timeout=90):
    """Read one COG window and resample onto the target (rows, cols) grid.

    The bbox is WGS84; it is reprojected into the COG's own CRS before the
    window is built (Sentinel-2 L2A tiles are UTM, so a raw from_bounds on a
    lon/lat bbox would read the wrong place).
    """
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds

    rs = getattr(Resampling, resampling)
    with rasterio.open(href) as src:
        bounds = transform_bounds("EPSG:4326", src.crs, *bbox_wgs84)
        win = from_bounds(*bounds, transform=src.transform)
        arr = src.read(1, window=win, out_shape=out_shape, resampling=rs)
        nodata = src.nodata
    arr = arr.astype(np.float64)
    if nodata is not None:
        arr[arr == nodata] = np.nan
    return arr


def reflectance(arr, scale=1e-4):
    """L2A DN -> BOA reflectance (Earth Search L2A stores DN * 10^4)."""
    a = np.asarray(arr, dtype=np.float64) * float(scale)
    return np.where((a < -0.05) | (a > 1.5), np.nan, a)


def rgb_from_bands(red, green, blue, pct=(2.0, 98.0)):
    """Percentile-stretched true-colour RGB in [0, 1] (NaN-safe)."""
    chans = []
    for b in (red, green, blue):
        b = np.asarray(b, dtype=np.float64)
        lo, hi = np.nanpercentile(b, pct)
        if not np.isfinite(lo) or not np.isfinite(hi) or hi <= lo:
            chans.append(np.zeros_like(b))
            continue
        chans.append(np.clip((b - lo) / (hi - lo), 0, 1))
    return np.dstack(chans)


def clay_ratio(swir16, swir22, eps=1e-6):
    """Clay-mineral ratio B11 / B12 (higher -> more clay/hydration).

    Division is guarded per pixel (B12 <= 0 -> NaN) instead of adding eps to
    the denominator, which would bias every ratio at real reflectance levels.
    """
    a = np.asarray(swir16, dtype=np.float64)
    b = np.asarray(swir22, dtype=np.float64)
    out = np.full(a.shape, np.nan, dtype=np.float64)
    ok = np.isfinite(a) & np.isfinite(b) & (b > eps)
    out[ok] = a[ok] / b[ok]
    return out


def build_s2_panels(item, bbox_wgs84, out_shape, timeout=90):
    """Fetch the panels the chip needs. Returns (panels, telemetry)."""
    hrefs = asset_hrefs(item)
    panels, tel = {}, {"item_id": (item or {}).get("id"),
                       "datetime": ((item or {}).get("properties") or {})
                       .get("datetime"),
                       "bands_requested": sorted(S2_ASSETS),
                       "bands_read": [], "bands_missing": []}
    raw = {}
    for name in S2_ASSETS:
        if name not in hrefs:
            tel["bands_missing"].append(name)
            continue
        try:
            raw[name] = reflectance(read_band(hrefs[name], bbox_wgs84,
                                              out_shape, timeout=timeout))
            tel["bands_read"].append(name)
        except Exception as exc:  # noqa: BLE001 -- degrade, never fabricate
            tel["bands_missing"].append(name)
            tel.setdefault("errors", {})[name] = f"{type(exc).__name__}: {exc}"
    if {"red", "green", "blue"} <= set(raw):
        panels["s2_rgb"] = rgb_from_bands(raw["red"], raw["green"], raw["blue"])
    if {"swir16", "swir22"} <= set(raw):
        panels["s2_swir_clay"] = clay_ratio(raw["swir16"], raw["swir22"])
    if "nir" in raw:
        with np.errstate(invalid="ignore", divide="ignore"):
            ndvi = ((raw["nir"] - raw["red"])
                    / (raw["nir"] + raw["red"] + 1e-6)
                    ) if "red" in raw else None
        if ndvi is not None:
            panels["ndvi"] = ndvi
    return panels, tel


def hillshade(dem, pixel_m=30.0, azimuth_deg=315.0, altitude_deg=45.0):
    """Shaded relief from a DEM array (no external deps beyond numpy)."""
    z = np.asarray(dem, dtype=np.float64)
    dy, dx = np.gradient(z, pixel_m)
    slope = np.arctan(np.hypot(dx, dy))
    aspect = np.arctan2(-dx, dy)
    az = np.radians(azimuth_deg)
    alt = np.radians(altitude_deg)
    shade = (np.sin(alt) * np.cos(slope)
             + np.cos(alt) * np.sin(slope) * np.cos(az - aspect))
    return np.clip(shade, 0, 1)
