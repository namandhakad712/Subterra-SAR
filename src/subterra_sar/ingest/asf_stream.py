"""Agent 1 -- Ingest & Stream Worker.

* Anonymous CMR granule search (exact telemetry, never raises).
* Earthdata credential discovery (env vars or ~/.netrc; values never logged).
* Byte-range HDF5 streaming reader for NISAR L/S GCOV granules: slice indices
  are computed in UTM space BEFORE any pixel array is read.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone

import numpy as np

CMR_GRANULE_URL = "https://cmr.earthdata.nasa.gov/search/granules.json"

DATASET_PATHS = {
    "L": {
        "HH": "/science/LSAR/GCOV/grids/frequencyA/HHHH",
        "HV": "/science/LSAR/GCOV/grids/frequencyA/HVHV",
        "VV": "/science/LSAR/GCOV/grids/frequencyA/VVVV",
        "x": "/science/LSAR/GCOV/grids/frequencyA/xCoordinates",
        "y": "/science/LSAR/GCOV/grids/frequencyA/yCoordinates",
        "projection": "/science/LSAR/GCOV/grids/frequencyA/projection",
        "granule": "/science/LSAR/identification/granuleId",
    },
    "S": {
        "HH": "/science/SSAR/GCOV/grids/frequencyA/HHHH",
        "HV": "/science/SSAR/GCOV/grids/frequencyA/HVHV",
        "VV": "/science/SSAR/GCOV/grids/frequencyA/VVVV",  # optional for S
        "x": "/science/SSAR/GCOV/grids/frequencyA/xCoordinates",
        "y": "/science/SSAR/GCOV/grids/frequencyA/yCoordinates",
        "projection": "/science/SSAR/GCOV/grids/frequencyA/projection",
        "granule": "/science/SSAR/identification/granuleId",
    },
}


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class EarthdataCredentials:
    username: str
    password: str
    source: str  # "env" | "netrc" -- password NEVER logged anywhere


def get_earthdata_credentials():
    """Locate Earthdata credentials. Returns None when absent."""
    user = os.environ.get("EARTHDATA_USERNAME")
    pwd = os.environ.get("EARTHDATA_PASSWORD")
    if user and pwd:
        return EarthdataCredentials(user, pwd, "env")
    try:
        import netrc
        path = os.path.join(os.path.expanduser("~"), ".netrc")
        if os.path.exists(path):
            n = netrc.netrc(path)
            for host in n.hosts:
                if "earthdata" in host.lower():
                    entry = n.authenticators(host)
                    if entry:
                        return EarthdataCredentials(entry[0], entry[2], "netrc")
    except Exception:
        return None
    return None


# --------------------------------------------------------------------------
def cmr_granule_query(short_name, bbox, temporal=None, page_size=10,
                      request_fn=None):
    """Anonymous CMR granule search. Returns a telemetry dict, never raises."""
    if request_fn is None:
        import requests

        def request_fn(url, params):
            return requests.get(url, params=params, timeout=30)
    params = {
        "short_name": short_name,
        "bounding_box": f"{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]}",
        "page_size": page_size,
    }
    if temporal:
        params["temporal"] = f"{temporal[0]},{temporal[1]}"
    telemetry = {
        "request_url": CMR_GRANULE_URL, "params": params,
        "short_name": short_name, "utc": utc_now(),
        "status": "OK", "http_status": None, "hits": 0, "granule_ids": [],
        "error": None,
    }
    try:
        resp = request_fn(CMR_GRANULE_URL, params=params)
        telemetry["http_status"] = getattr(resp, "status_code", None)
        entries = resp.json().get("feed", {}).get("entry", [])
        ids = [e.get("id", "") for e in entries]
        urls = []
        for e in entries:
            for link in e.get("links", []):
                href = link.get("href", "")
                if href.startswith("https://") and href.endswith(".h5"):
                    urls.append(href)
                    break
            if len(urls) >= 3:
                break
        try:
            telemetry["hits"] = int(resp.headers.get("CMR-Hits", len(ids)))
        except (TypeError, ValueError):
            telemetry["hits"] = len(ids)
        telemetry["granule_ids"] = ids
        telemetry["data_urls"] = urls
    except Exception as exc:  # noqa: BLE001
        telemetry["status"] = "NETWORK_UNAVAILABLE"
        telemetry["error"] = f"{type(exc).__name__}: {exc}"
    return telemetry


# --------------------------------------------------------------------------
class NisarGcovReader:
    """Byte-range capable NISAR GCOV reader (file or fsspec HTTPS driver)."""

    def __init__(self, h5file, band, source):
        self._f = h5file
        self.band = band
        self.source = source
        self.paths = DATASET_PATHS[band]
        for key in ("HH", "HV", "x", "y", "projection", "granule"):
            if self.paths[key] not in self._f:
                self._f.close()
                raise FileNotFoundError(
                    f"Required NISAR dataset missing: {self.paths[key]}")
        self.granule_id = self._read_string(self.paths["granule"])
        self.epsg = int(np.asarray(self._f[self.paths["projection"]])[()])
        self.x = np.asarray(self._f[self.paths["x"]])
        self.y = np.asarray(self._f[self.paths["y"]])
        self.shape = (len(self.y), len(self.x))

    # -- constructors ------------------------------------------------------
    @classmethod
    def open_file(cls, path, band="L"):
        import h5py
        return cls(h5py.File(path, "r"), band, source=str(path))

    @classmethod
    def open_https(cls, url, band="L", credentials=None, storage_options=None,
                   fs=None):
        """HTTP byte-range streaming open (fsspec + h5py). No full download:
        h5py reads only the chunks backing the requested slice.

        fs: optional pre-built fsspec filesystem (e.g. from
        earthaccess.get_fsspec_https_session()). This is the Earthdata-
        recommended bearer-token route for cloud-hosted granules and takes
        precedence over credentials/storage_options.
        """
        import h5py
        if fs is None:
            try:
                import fsspec
            except ImportError as exc:
                raise ImportError(f"fsspec required for HTTPS streaming: {exc}")
            opts = dict(storage_options or {})
            if credentials is not None:
                opts.setdefault("client_kwargs", {})
                opts["client_kwargs"].setdefault(
                    "auth", (credentials.username, credentials.password))
            fs = fsspec.filesystem("https", **opts)
        return cls(h5py.File(fs.open(url, "rb"), "r"), band, source=url)

    # -- helpers -----------------------------------------------------------
    def _read_string(self, path):
        raw = self._f[path][()]
        if isinstance(raw, np.ndarray):
            raw = raw[()] if raw.shape == () else raw.flat[0]
        if isinstance(raw, (bytes, np.bytes_)):
            return raw.decode("utf-8", "replace")
        return str(raw)

    def close(self):
        try:
            self._f.close()
        except Exception:
            pass

    def _row_range(self, ymin, ymax):
        y = np.asarray(self.y, dtype=np.float64)
        if y.size and y[0] > y[-1]:  # descending northing
            r0 = int(np.searchsorted(-y, -ymax, side="left"))
            r1 = int(np.searchsorted(-y, -ymin, side="right"))
        else:  # ascending northing
            r0 = int(np.searchsorted(y, ymin, side="left"))
            r1 = int(np.searchsorted(y, ymax, side="right"))
        return r0, r1

    def _col_range(self, xmin, xmax):
        x = np.asarray(self.x, dtype=np.float64)
        c0 = int(np.searchsorted(x, xmin, side="left"))
        c1 = int(np.searchsorted(x, xmax, side="right"))
        return c0, c1

    def read_bbox(self, bbox_utm):
        """Read only the pixels whose centres fall inside the UTM bbox.

        bbox_utm = (xmin, ymin, xmax, ymax). Slice indices are computed from
        the coordinate axes BEFORE any 2-D array is touched.
        """
        xmin, ymin, xmax, ymax = bbox_utm
        r0, r1 = self._row_range(ymin, ymax)
        c0, c1 = self._col_range(xmin, xmax)
        r0, r1 = max(0, r0), min(self.shape[0], max(r0 + 1, r1))
        c0, c1 = max(0, c0), min(self.shape[1], max(c0 + 1, c1))
        out = {
            "HH": np.asarray(self._f[self.paths["HH"]][r0:r1, c0:c1]),
            "HV": np.asarray(self._f[self.paths["HV"]][r0:r1, c0:c1]),
            "x": self.x[c0:c1], "y": self.y[r0:r1],
            "epsg": self.epsg, "granule_id": self.granule_id,
            "slice": (r0, r1, c0, c1), "source": self.source,
        }
        if self.paths["VV"] in self._f:
            out["VV"] = np.asarray(self._f[self.paths["VV"]][r0:r1, c0:c1])
        return out


def stream_granule_slice(url, bbox_utm, credentials=None, band="L", fs=None):
    """Attempt an authenticated/anonymous byte-range slice. Never raises.

    fs: optional pre-built fsspec filesystem (earthaccess EDL session).
    """
    telemetry = {"url": url, "stage": "BYTE_RANGE_READ", "utc": utc_now(),
                 "status": "OK", "error": None,
                 "fs_session": "earthaccess_https" if fs is not None else None}
    try:
        reader = NisarGcovReader.open_https(url, band=band,
                                            credentials=credentials, fs=fs)
        try:
            data = reader.read_bbox(bbox_utm)
            telemetry["slice_shape"] = data["HH"].shape
            telemetry["granule_id"] = data["granule_id"]
        finally:
            reader.close()
    except Exception as exc:  # noqa: BLE001
        telemetry["status"] = "FAILED"
        telemetry["error"] = f"{type(exc).__name__}: {exc}"
    return telemetry
