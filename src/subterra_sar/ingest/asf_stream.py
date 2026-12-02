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

# compact-pol covariance terms (same grid, alternate covariance naming):
# verified live 2026-11-30 on Bhoonidhi NISAR_S2_*_CRNA products
# (state/bhoonidhi_sband_round.json, Actions run 46435088087 h5_tree_sample):
# grids/frequencyA carries RHRH / RHRV / RVRV and NO HHHH / HVHV.
COMPACT_POL_TERMS = {"HH": "RHRH", "HV": "RHRV", "VV": "RVRV"}


def _compact_paths(band):
    """Effective path dict with compact-pol terms mapped onto HH/HV/VV."""
    base = DATASET_PATHS[band]
    prefix = base["HH"].rsplit("/", 1)[0]
    out = {k: base[k] for k in ("x", "y", "projection", "granule")}
    for key, term in COMPACT_POL_TERMS.items():
        out[key] = f"{prefix}/{term}"
    return out


def resolve_pol_paths(band, h5file):
    """Effective dataset paths for full-pol OR compact-pol NISAR GCOV.

    Full-pol (HHHH/HVHV[/VVVV]) is preferred. Compact-pol products (e.g.
    Bhoonidhi NISAR_S2_*_CRNA) carry RHRH/RHRV/RVRV covariance terms
    instead; the co-pol term RHRH maps onto the HH key (recorded via
    pol_mode="compact"), RHRV onto HV, RVRV onto VV. Raises
    FileNotFoundError naming both layouts when neither is present.
    """
    base = DATASET_PATHS[band]
    if base["HH"] in h5file and base["HV"] in h5file:
        return dict(base), "full"
    cr = _compact_paths(band)
    if cr["HH"] in h5file and cr["HV"] in h5file:
        return cr, "compact"
    raise FileNotFoundError(
        f"Required NISAR {band}-band covariance grids missing: neither "
        f"full-pol {base['HH']}/{base['HV']} nor compact-pol "
        f"{cr['HH']}/{cr['HV']} is present in this GCOV product")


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


def get_edl_bearer_token(env_file=None):
    """EDL bearer JWT from env (value is never logged). None when absent.

    Library contract: WITHOUT an explicit ``env_file`` this reads the
    environment only, so callers stay deterministic and testable. A CLI that
    wants the convenience of a gitignored ``.env`` must pass the path
    explicitly (round-10b: an implicit fallback made the library's behaviour
    depend on a file in the working tree and broke the blocked-without-token
    contract).
    """
    tok = (os.environ.get("SUBTERRA_EDL_TOKEN")
           or os.environ.get("EARTHDATA_TOKEN") or "")
    tok = tok.strip()
    if tok:
        return tok
    if env_file is None:
        return None
    from pathlib import Path
    try:
        path = Path(env_file)
        if not path.exists():
            return None
        for line in path.read_text(encoding="utf-8",
                                   errors="replace").splitlines():
            if line.startswith(("SUBTERRA_EDL_TOKEN=", "EARTHDATA_TOKEN=")):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    return val
    except OSError:
        return None
    return None


def edl_token_fingerprint(token):
    """First 12 hex of SHA-256 of the token (provenance; never the value)."""
    import hashlib
    return hashlib.sha256((token or "").encode()).hexdigest()[:12]


def build_edl_bearer_fs(token=None):
    """fsspec https filesystem carrying an EDL bearer Authorization header.

    The ASF/Cumulus egress proxy accepts `Authorization: Bearer <JWT>` and
    mints a presigned CloudFront URL (HTTP 303) directly -- no URS OAuth
    round-trip (which basic auth cannot clear, and which is additionally
    TCP-unreachable from the dev sandbox; state/anonymous_access_probe.json
    steps 2f/6a). Verified live 2026-11-29 from the dev sandbox.
    """
    if token is None:
        token = get_edl_bearer_token()
        if token is None:
            raise RuntimeError(
                "no EDL bearer token available (set SUBTERRA_EDL_TOKEN or "
                "EARTHDATA_TOKEN)")
    import fsspec
    return fsspec.filesystem(
        "https", headers={"Authorization": f"Bearer {token}"})


def plain_https_fs():
    """Header-less fsspec https filesystem (for presigned-URL access)."""
    import fsspec
    return fsspec.filesystem("https")


def resolve_presigned_url(url, token, timeout=60):
    """Exchange an EDL bearer token for a server-minted presigned URL.

    The ASF/Cumulus egress proxy answers 303 + Location (a presigned
    CloudFront URL, ~1 h validity) when presented with the bearer header.
    The signature must never be logged; only host + expiry may be recorded.
    """
    import requests
    r = requests.get(url, headers={"Authorization": f"Bearer {token}"},
                     allow_redirects=False, timeout=timeout)
    if r.status_code not in (301, 302, 303, 307) or "Location" not in r.headers:
        raise RuntimeError(f"presigned URL resolution failed: HTTP "
                           f"{r.status_code}")
    return r.headers["Location"]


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
def cmr_granule_pairs(short_name, bbox, temporal=None, page_size=10,
                      request_fn=None):
    """CMR search returning [(granule_id, data_url), ...] + telemetry.

    Same telemetry contract as cmr_granule_query, but pairs ids with their
    .h5 links so the live pipeline can pick a different-date secondary
    granule for temporal persistence.
    """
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
    telemetry = {"request_url": CMR_GRANULE_URL, "params": params,
                 "short_name": short_name, "utc": utc_now(),
                 "status": "OK", "http_status": None, "hits": 0,
                 "error": None, "pairs": []}
    pairs = []
    try:
        resp = request_fn(CMR_GRANULE_URL, params=params)
        telemetry["http_status"] = getattr(resp, "status_code", None)
        entries = resp.json().get("feed", {}).get("entry", [])
        try:
            telemetry["hits"] = int(resp.headers.get("CMR-Hits", len(entries)))
        except (TypeError, ValueError):
            telemetry["hits"] = len(entries)
        for e in entries:
            for link in e.get("links", []):
                href = link.get("href", "")
                if href.endswith(".h5"):
                    pairs.append((e.get("id", ""), href))
                    break
        telemetry["pairs"] = pairs
    except Exception as exc:  # noqa: BLE001
        telemetry["status"] = "NETWORK_UNAVAILABLE"
        telemetry["error"] = f"{type(exc).__name__}: {exc}"
    return pairs, telemetry


# --------------------------------------------------------------------------
class NisarGcovReader:
    """Byte-range capable NISAR GCOV reader (file or fsspec HTTPS driver)."""

    def __init__(self, h5file, band, source):
        self._f = h5file
        self.band = band
        self.source = source
        self.paths, self.pol_mode = resolve_pol_paths(band, h5file)
        self.pol_note = (None if self.pol_mode == "full" else
                         "compact-pol covariance terms mapped: HH<-%s, "
                         "HV<-%s, VV<-%s" % tuple(
                             COMPACT_POL_TERMS[k] for k in ("HH", "HV", "VV")))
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

    def has_band(self, band):
        """True when the granule carries a usable covariance grid (full or
        compact-pol layout)."""
        try:
            resolve_pol_paths(band, self._f)
            return True
        except FileNotFoundError:
            return False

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


# ------------------------------------------- round-9 directive item 5
# Strict same-radar-mode temporal pairing.  NISAR GCOV granules carry a
# polarization/product-mode token (DHDH, QPDH, DHNA, CRNA, ...) in the
# granule id, e.g. NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_....  A
# DHDH (dual-pol HH/HV) scene and a QPDH (compact-pol hybrid) scene are
# radiometrically DIFFERENT observations: cross-mode 12/24-day
# "persistence" comparisons confound mode changes with real change, so
# only DHDH<->DHDH or QPDH<->QPDH pairs may be compared -- never QPDH
# against DHDH (round-9 directive item 5; the round-8 Thar fusion caveat
# "cross-product-type QPDH-2005 vs DHDH-4005" made this binding).
import re as _re

_RADAR_MODE_RE = _re.compile(r"_(?:\d{4})_([A-Z]{4})_[A-Z]_")


def radar_mode_token(granule_id_or_url):
    """DHDH / QPDH / DHNA / CRNA / ... mode token, or None if absent."""
    if not granule_id_or_url:
        return None
    m = _RADAR_MODE_RE.search(str(granule_id_or_url))
    return m.group(1) if m else None


def same_radar_mode(a, b):
    """True only when BOTH granules carry the SAME mode token."""
    ta, tb = radar_mode_token(a), radar_mode_token(b)
    return ta is not None and tb is not None and ta == tb


def _entry_mode(gid, url):
    """Mode token from the granule id, falling back to its data URL."""
    return radar_mode_token(gid) or radar_mode_token(url)


def mode_bearing_id(*identifiers):
    """First identifier whose text carries a NISAR mode token.

    Real CMR entry ids are OPAQUE provider ids (G4410701879-ASF) with no
    mode token; the granule name lives in the data URL. Callers that must
    pass a single identifier to radar_mode_token/same_radar_mode/
    select_secondary_same_mode should pass mode_bearing_id(gid, url)
    instead of `gid or url` (a truthy token-less gid would mask the URL).
    Returns None when NO identifier carries a token.
    """
    for ident in identifiers:
        if ident and radar_mode_token(ident):
            return ident
    return None


def select_secondary_same_mode(entries, primary_id, primary_acq):
    """Pick the temporal-persistence secondary: same MODE, different DATE.

    entries: [(gid, url, acq), ...] same-frame granules; primary_id the
    selected primary granule id/url; primary_acq its acquisition date.
    Newest first, but a different-DATE same-MODE granule always beats a
    newer cross-MODE one; returns None when no same-mode different-date
    granule exists (temporal persistence then records UNAVAILABLE -- an
    honest no-pair, never a cross-mode comparison).
    """
    pmode = radar_mode_token(primary_id)
    if pmode is None:
        return None
    mode_ok = []
    for e in entries:
        gid, url, acq = e
        if _entry_mode(gid, url) != pmode:
            continue
        if primary_acq is not None and acq is not None \
                and acq[:10] == primary_acq[:10]:
            continue
        mode_ok.append(e)
    if not mode_ok:
        return None
    dated = [e for e in mode_ok if e[2]]
    if dated:
        return max(dated, key=lambda e: e[2])
    return mode_ok[0]
