"""Round-11 Gate 1 -- deterministic local OSM index (Geofabrik ``.osm.pbf``).

Round 10 left Gate 1 as ``INCOMPLETE_INPUTS`` because every Overpass mirror was
unreachable for the whole window, so a candidate could not be checked against
roads, canals, railways, pipelines and border fences at all.

This module replaces the remote query with a local, versioned extract read
through GDAL's OSM driver (via ``pyogrio``), which is already part of the
environment.  No network is involved at gate time, no API can rate-limit the
audit, and the extract's SHA-256 is written into the gate telemetry so the
evidence can be re-derived.

Usage::

    from subterra_sar.ingest.osm_local import fetch_osm_lines_local
    lines, tel = fetch_osm_lines_local(bbox, 32642)

``bbox`` is (west, south, east, north) in degrees.  ``lines`` are shapely
LineStrings in the requested CRS, matching the Overpass fetcher's contract so
Gate 1 cannot tell which source produced them -- except through the telemetry.
"""
from __future__ import annotations

import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path

__all__ = [
    "DEFAULT_RELPATH", "default_pbf_path", "fetch_osm_lines_local",
    "classify_tags", "pbf_sha256",
]

DEFAULT_RELPATH = Path("data") / "aux" / "osm" / "western-zone-latest.osm.pbf"
ENV_VAR = "SUBTERRA_OSM_PBF"
OSM_DIR_RELPATH = Path("data") / "aux" / "osm"

# Gate 1's reject classes: anything a human built on the surface that can
# produce a linear radar contrast (road, railway, canal lining, pipeline,
# border wall/fence).
BARRIER_VALUES = {"fence", "wall", "hedge", "city_wall", "retaining_wall",
                  "embankment", "ditch", "guard_rail"}
CANAL_VALUES = {"canal", "drain", "ditch"}


def _utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_pbf_path():
    """Resolve the extract: ``$SUBTERRA_OSM_PBF`` wins, else the repo default."""
    env = os.environ.get(ENV_VAR)
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[3] / DEFAULT_RELPATH


def osm_dir():
    return Path(__file__).resolve().parents[3] / OSM_DIR_RELPATH


def extract_paths():
    """Every local extract, env override first, then the osm dir sorted."""
    out = []
    env = os.environ.get(ENV_VAR)
    if env and Path(env).exists():
        out.append(Path(env))
    d = osm_dir()
    if d.exists():
        out.extend(sorted(p for p in d.glob("*.osm.pbf") if p.is_file()))
    seen, uniq = set(), []
    for p in out:
        if str(p) not in seen:
            seen.add(str(p))
            uniq.append(p)
    return uniq


_BOUNDS: dict[str, tuple] = {}


def extract_bounds(path):
    """(min_lon, min_lat, max_lon, max_lat) of an extract, cached per file.

    This is the coverage contract: a 223 MB "western-zone" extract ends at
    25.45 N and therefore does NOT contain the Thar desert (27 N).  Reading it
    for a Thar bbox returns zero features, and a gate that treats that as a
    clean pass is the exact round-10 failure mode.
    """
    key = str(path)
    if key not in _BOUNDS:
        import pyogrio
        info = pyogrio.read_info(str(path), layer="lines")
        b = tuple(float(v) for v in info["total_bounds"])
        _BOUNDS[key] = b
    return _BOUNDS[key]


def _covers(bounds, bbox):
    return (bounds[0] <= float(bbox[0]) and bounds[1] <= float(bbox[1])
            and bounds[2] >= float(bbox[2]) and bounds[3] >= float(bbox[3]))


def pick_extract(bbox, paths=None):
    """First extract whose bounds cover the bbox, else None."""
    for p in (extract_paths() if paths is None else paths):
        try:
            if _covers(extract_bounds(p), bbox):
                return p
        except Exception:  # noqa: BLE001 - a broken extract must not silent-pass
            continue
    return None


def pbf_sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def classify_tags(tags):
    """Map an OSM tag dict/row to a Gate-1 class, or None if irrelevant."""
    def _get(key):
        v = tags.get(key) if hasattr(tags, "get") else None
        if v is None:
            return ""
        try:
            import math
            if isinstance(v, float) and math.isnan(v):
                return ""
        except Exception:  # pragma: no cover - defensive
            pass
        return str(v).strip()

    if _get("highway"):
        return "road"
    if _get("railway"):
        return "railway"
    if _get("waterway") in CANAL_VALUES:
        return "canal"
    if _get("man_made") == "pipeline" or _get("pipeline"):
        return "pipeline"
    if _get("barrier") in BARRIER_VALUES:
        return "barrier"
    if _get("power") == "line":
        return "powerline"
    return None


_CACHE: dict = {}


def _read_layer(path, layer, bbox):
    import pyogrio
    import geopandas as gpd  # noqa: F401  (ensures the array backend is present)

    w, s, e, n = (float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3]))
    return pyogrio.read_dataframe(str(path), layer=layer,
                                  bbox=(w, s, e, n), read_geometry=True)


def fetch_osm_lines_local(bbox, grid_epsg, pbf_path=None, use_cache=True):
    """Local replacement for ``auxdata.fetch_osm_lines`` (same return contract).

    Returns ``(lines, tel)``.  A missing extract, a bbox outside every extract's
    coverage, or an unreadable extract is a loud status with zero lines -- never
    a silent "clean" result, because Gate 1 must report INCOMPLETE_INPUTS for
    any of those.
    """
    explicit = pbf_path is not None
    path = Path(pbf_path) if explicit else pick_extract(bbox)
    tel = {
        "source": "osm-geofabrik-local",
        "utc": _utc_now(),
        "status": "OK",
        "error": None,
        "pbf": (None if path is None else str(path)),
        "pbf_present": bool(path is not None and path.exists()),
        "pbf_bytes": (int(path.stat().st_size)
                      if path is not None and path.exists() else 0),
        "bbox": [float(b) for b in bbox],
        "grid_epsg": int(grid_epsg),
        "n_features": 0,
        "n_lines": 0,
        "classes": {},
        "extracts_available": [str(p) for p in extract_paths()],
    }
    if path is None:
        tel["status"] = "BBOX_OUTSIDE_EXTRACT"
        tel["error"] = ("no local OSM extract covers the requested bbox "
                        f"{[round(float(b), 3) for b in bbox]}; extracts: "
                        f"{tel['extracts_available']}")
        return [], tel
    if not path.exists():
        tel["status"] = "FILE_MISSING"
        tel["error"] = (f"local OSM extract not found: {path} "
                        f"(download with tools/osm_extract_download.py)")
        return [], tel
    try:
        bounds = extract_bounds(path)
        tel["extract_bounds"] = [round(v, 4) for v in bounds]
        if not _covers(bounds, bbox):
            tel["status"] = "BBOX_OUTSIDE_EXTRACT"
            tel["error"] = (f"extract {path.name} spans {tel['extract_bounds']} "
                            f"and does not cover the bbox "
                            f"{[round(float(b), 3) for b in bbox]}")
            return [], tel
    except Exception as exc:  # noqa: BLE001
        tel["status"] = "FAILED"
        tel["error"] = f"{type(exc).__name__}: {exc}"
        return [], tel

    key = (str(path), round(float(bbox[0]), 4), round(float(bbox[1]), 4),
           round(float(bbox[2]), 4), round(float(bbox[3]), 4), int(grid_epsg))
    if use_cache and key in _CACHE:
        lines, cached = _CACHE[key]
        tel.update({k: v for k, v in cached.items()
                    if k not in ("bbox", "utc", "pbf")})
        tel["cached"] = True
        return lines, tel

    try:
        from shapely.geometry import LineString

        gdf = _read_layer(path, "lines", bbox)
        tel["n_features"] = int(len(gdf))
        if len(gdf) == 0:
            _CACHE[key] = ([], dict(tel))
            return [], tel

        # GDAL's OSM lines layer carries the useful tags as columns; the
        # geometry column name follows the driver ("geometry").
        rows = gdf.to_dict("records")
        geom_col = gdf.geometry.name
        lines = []
        classes: dict[str, int] = {}
        for rec in rows:
            geom = rec.get(geom_col)
            if geom is None or getattr(geom, "is_empty", True):
                continue
            cls = classify_tags(rec)
            if cls is None:
                continue
            parts = getattr(geom, "geoms", [geom])
            for part in parts:
                if not isinstance(part, LineString) or part.is_empty:
                    continue
                lines.append(part)
                classes[cls] = classes.get(cls, 0) + 1

        if lines:
            from pyproj import Transformer
            tr = Transformer.from_crs(4326, int(grid_epsg), always_xy=True)
            proj = []
            for ln in lines:
                xs, ys = tr.transform([p[0] for p in ln.coords],
                                      [p[1] for p in ln.coords])
                proj.append(LineString(list(zip(xs, ys))))
            lines = proj

        tel["n_lines"] = len(lines)
        tel["classes"] = classes
        tel["n_filtered_out"] = int(tel["n_features"] - sum(classes.values()))
        _CACHE[key] = (lines, dict(tel))
        return lines, tel
    except Exception as exc:  # noqa: BLE001
        tel["status"] = "FAILED"
        tel["error"] = f"{type(exc).__name__}: {exc}"
        return [], tel
