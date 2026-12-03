"""Agent 1b -- Bhoonidhi (NRSC/ISRO) S-band access client.

Implements the Bhoonidhi Data Access Software Interface Specification
(SIS): https://bhoonidhi.nrsc.gov.in/bhoonidhi-api/

Endpoints (verbatim from the SIS page):
- POST /auth/token   {"userId", "password", "grant_type": "password"}
                     -> {"access_token", "refresh_token", "expires_in"}
- POST /auth/logout  Authorization: Bearer <refresh_token> (session hygiene)
- POST /data/search  STAC search (collections / bbox / datetime / cql2-json
                     Online filter; pagination via links rel="next")
- GET  /download?id=<item>&collection=<name>   Bearer; client-side paced
                     <= 2 requests/min per IP (SIS rate limit)

Mission invariants:
- Credentials NEVER appear in telemetry, logs or exception text.
- Every network interaction records machine-readable telemetry.
- Downloads stream to disk in bounded chunks (never fully buffered).
- Default transport is `requests`; injectable for offline unit tests.
"""
from __future__ import annotations

import hashlib
import os
import re
import time
from datetime import datetime, timezone
from urllib.parse import urlencode

BHOO_BASE_URL = "https://bhoonidhi-api.nrsc.gov.in"
NISAR_SSAR_GCOV = "NISAR_SSAR_GCOV"
SEARCH_LIMIT_MAX = 500
# SIS rate limit: download 2 requests/min per IP -> pace with a margin.
DOWNLOAD_MIN_INTERVAL_S = 31.0
DOWNLOAD_RETRY_WAIT_S = 35.0
CHUNK_BYTES = 1 << 20  # 1 MiB streaming chunks


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _is_no_results(resp):
    """True when a 404 body is the service's NO RESULTS FOUND answer."""
    text = getattr(resp, "text", "") or ""
    if "NO RESULTS FOUND" in text.upper():
        return True
    try:
        data = resp.json()
    except Exception:  # noqa: BLE001
        return False
    return str((data or {}).get("Description", "")).strip().upper() in (
        "NO RESULTS FOUND", "")


class BhoonidhiError(RuntimeError):
    """Typed Bhoonidhi client error. NEVER carries credential values."""

    def __init__(self, code, message, http_status=None):
        super().__init__(f"[{code}] {message}")
        self.code = code
        self.http_status = http_status


def _content_range_start(resp):
    """Start byte of a 206 response ("Content-Range: bytes S-E/T"), or None.

    R11M8: the gateway can answer 206 with the whole object, so the status code
    alone does not prove the requested offset was honoured.
    """
    headers = getattr(resp, "headers", None)
    if not headers:
        return None
    try:
        value = headers.get("Content-Range") or headers.get("content-range")
    except Exception:  # noqa: BLE001 - defensive: any header object shape
        return None
    if not value:
        return None
    match = re.match(r"bytes\s+(\d+)-", str(value).strip())
    return int(match.group(1)) if match else None


class BhoonidhiClient:
    """Telemetry-first Bhoonidhi API client (auth / STAC search / download)."""

    def __init__(self, base_url=BHOO_BASE_URL, transport=None, sleep=None,
                 monotonic=None, timeout=(30, 300)):
        self._base = base_url.rstrip("/")
        self._transport = transport
        if self._transport is None:
            import requests
            self._transport = requests
        self._sleep = sleep if sleep is not None else time.sleep
        self._monotonic = monotonic if monotonic is not None else time.monotonic
        self._timeout = timeout
        self._access_token = None
        self._refresh_token = None
        self._expires_in = None
        self._last_download_request = None
        self.telemetry = []

    # ------------------------------------------------------------------ auth
    @property
    def authenticated(self):
        return self._access_token is not None

    def authenticate(self, user_id, password):
        """POST /auth/token (grant_type=password). The password is used for
        this request only and is never stored, logged or re-serialised."""
        body = {"userId": user_id, "password": password,
                "grant_type": "password"}
        resp = self._transport.post(
            f"{self._base}/auth/token", json=body,
            headers={"Accept": "application/json"}, timeout=self._timeout)
        code = getattr(resp, "status_code", None)
        if code == 200:
            data = resp.json()
            self._access_token = data.get("access_token")
            self._refresh_token = data.get("refresh_token")
            self._expires_in = data.get("expires_in")
            if not self._access_token:
                raise BhoonidhiError(
                    "AUTH_MALFORMED_RESPONSE",
                    "token response lacks access_token")
            tele = {"endpoint": "/auth/token", "utc": utc_now(), "http": 200,
                    "status": "OK", "token_type": data.get("token_type"),
                    "expires_in": self._expires_in}
            self.telemetry.append(tele)
            return tele
        if code == 401:
            raise BhoonidhiError(
                "AUTH_UNAUTHORIZED", "incorrect userId or password", 401)
        if code == 403:
            raise BhoonidhiError(
                "AUTH_MAX_SESSIONS",
                "max sessions already active: logout via /auth/logout "
                "(Bearer refresh_token) or re-use the active session", 403)
        if code == 429:
            raise BhoonidhiError(
                "AUTH_RATE_LIMITED",
                "token endpoint rate limit exceeded (20 requests/h per IP)",
                429)
        raise BhoonidhiError("AUTH_HTTP_ERROR", f"unexpected HTTP {code}",
                             code)

    def _auth_headers(self):
        if not self._access_token:
            raise BhoonidhiError("NOT_AUTHENTICATED",
                                 "call authenticate() first")
        return {"Authorization": f"Bearer {self._access_token}",
                "Accept": "application/json"}

    def logout(self):
        """POST /auth/logout (Bearer refresh_token) -- session hygiene."""
        if not self._refresh_token:
            raise BhoonidhiError("NO_REFRESH_TOKEN", "nothing to log out")
        resp = self._transport.post(
            f"{self._base}/auth/logout", json={},
            headers={"Authorization": f"Bearer {self._refresh_token}"},
            timeout=self._timeout)
        return {"endpoint": "/auth/logout",
                "http": getattr(resp, "status_code", None),
                "utc": utc_now()}

    # ---------------------------------------------------------------- search
    def search(self, collections, bbox=None, datetime_range=None,
               online_only=True, limit=100, max_pages=10):
        """STAC POST /data/search. Returns (features, telemetry) and never
        raises on HTTP/network failures -- telemetry carries the status,
        matching the cmr_granule_query contract used by the ingest agents."""
        body = {"collections": list(collections),
                "limit": max(1, min(int(limit), SEARCH_LIMIT_MAX))}
        if bbox is not None:
            body["bbox"] = [float(v) for v in bbox]
        if datetime_range is not None:
            body["datetime"] = datetime_range
        if online_only:
            body["filter"] = {"args": [{"property": "Online"}, "Y"],
                              "op": "eq"}
            body["filter-lang"] = "cql2-json"
        tele = {"endpoint": "/data/search", "utc": utc_now(),
                "collections": list(collections), "status": "OK",
                "http": None, "pages": 0, "returned": 0, "error": None}
        features = []
        url = f"{self._base}/data/search"
        try:
            while url and tele["pages"] < max_pages:
                resp = self._transport.post(
                    url, json=body, headers=self._auth_headers(),
                    timeout=self._timeout)
                tele["http"] = getattr(resp, "status_code", None)
                if tele["http"] == 404 and _is_no_results(resp):
                    # the service's documented zero-result answer: an honest
                    # EMPTY census, not a broken query (round-10 Sahara)
                    tele["status"] = "NO_RESULTS_FOUND"
                    tele["error"] = None
                    break
                if tele["http"] != 200:
                    tele["status"] = f"HTTP_{tele['http']}"
                    tele["error"] = "search request failed"
                    break
                data = resp.json()
                features.extend(data.get("features") or [])
                tele["pages"] += 1
                url = None
                for link in data.get("links") or []:
                    if link.get("rel") == "next" and link.get("href"):
                        url = link["href"]
                        break
        except BhoonidhiError:
            raise
        except Exception as exc:  # noqa: BLE001
            tele["status"] = "NETWORK_UNAVAILABLE"
            tele["error"] = f"{type(exc).__name__}: {exc}"
        tele["returned"] = len(features)
        self.telemetry.append(tele)
        return features, tele

    def search_nisar_sband(self, bbox, datetime_range=None, online_only=True,
                           limit=100, max_pages=10):
        """Census helper: NISAR S-band GCOV collection over an AOI bbox."""
        return self.search([NISAR_SSAR_GCOV], bbox=bbox,
                           datetime_range=datetime_range,
                           online_only=online_only, limit=limit,
                           max_pages=max_pages)

    # -------------------------------------------------------------- download
    def _pace_download(self):
        if self._last_download_request is not None:
            wait = DOWNLOAD_MIN_INTERVAL_S - (
                self._monotonic() - self._last_download_request)
            if wait > 0:
                self._sleep(wait)

    def download(self, item_id, collection, dest_path, max_bytes=None,
                 max_attempts=5, resume=True, retry_wait_s=None, reauth=None):
        """GET /download?id=&collection= (Bearer), streamed to dest_path.

        Honors the documented download contract: 412 (concurrent downloads
        exceeded) and 429 (rate limited) wait and retry; 404 means the
        product is not on online storage; 504 restarts the transfer.
        Returns telemetry with the SHA-256 of the file as written.

        Round-10 robustness (real failure 2026-12-01): S-band granules are
        GB-scale and the server can drop a long transfer mid-stream
        (`Read timed out` at ~947 MB). A partial file is now RESUMED with an
        HTTP `Range: bytes=<size>-` request; a 206 appends, a 200 (server
        ignored Range) restarts cleanly, a 416 restarts. The final digest is
        always of the WHOLE file, and attempts/resumed bytes are recorded.

        Round-11 (R11M6, real failure 2026-12-02): a multi-GB DHNA transfer
        hit HTTP 401 at ~4 GB -- the bearer token expires before the transfer
        finishes.  ``reauth`` is an optional zero-argument callable that
        refreshes the session; when supplied, a 401/403 refreshes and RESUMES
        from the current offset instead of losing the partial file.
        """
        query = urlencode({"id": item_id, "collection": collection})
        url = f"{self._base}/download?{query}"
        attempt = 0
        resumed_from = 0
        reauths = 0
        if resume and os.path.exists(dest_path):
            resumed_from = os.path.getsize(dest_path)
        offset = resumed_from
        while True:
            attempt += 1
            self._pace_download()
            self._last_download_request = self._monotonic()
            started = self._monotonic()
            headers = dict(self._auth_headers())
            if offset:
                headers["Range"] = f"bytes={offset}-"
            attempt_offset = offset
            resp = self._transport.get(
                url, headers=headers, stream=True,
                timeout=self._timeout)
            code = getattr(resp, "status_code", None)
            if code in (412, 429):
                if attempt >= max_attempts:
                    raise BhoonidhiError(
                        "DOWNLOAD_BUSY",
                        f"HTTP {code} persisted after {attempt} attempts",
                        code)
                self._sleep(DOWNLOAD_RETRY_WAIT_S)
                continue
            if code == 404:
                raise BhoonidhiError(
                    "PRODUCT_NOT_ONLINE",
                    "product is not available for online download "
                    "(Online=N products require Bhoonidhi Browse&Order)",
                    404)
            if code == 504:
                if attempt >= max_attempts:
                    raise BhoonidhiError(
                        "DOWNLOAD_INTERRUPTED",
                        "gateway timeout persisted after "
                        f"{attempt} attempts", 504)
                continue
            if code in (401, 403):
                # R11M6: the bearer token expires mid-transfer on multi-GB
                # granules.  Refresh and RESUME from the current offset; never
                # discard the partial file.
                if attempt >= max_attempts:
                    raise BhoonidhiError(
                        "DOWNLOAD_AUTH_EXPIRED",
                        f"HTTP {code} persisted after {attempt} attempts "
                        f"({offset} bytes already on disk)", code)
                if reauth is None:
                    raise BhoonidhiError(
                        "DOWNLOAD_AUTH_EXPIRED",
                        f"HTTP {code}: no reauth callback supplied, so the "
                        f"{offset}-byte partial cannot be resumed", code)
                reauth()
                reauths += 1
                self._sleep(retry_wait_s if retry_wait_s is not None else 2.0)
                continue
            if code == 416:
                # requested range beyond EOF -> the partial file is corrupt
                offset = 0
                resume = False
                if attempt >= max_attempts:
                    raise BhoonidhiError(
                        "DOWNLOAD_RANGE_REJECTED",
                        "HTTP 416 persisted after "
                        f"{attempt} attempts", 416)
                continue
            if code == 206:
                # R11M8: a 206 alone does not prove the server honoured our
                # offset.  The Bhoonidhi gateway can answer 206 with the WHOLE
                # object; appending that to a partial file yields a file of the
                # right length but with duplicated head bytes and an HDF5 that
                # will not open ("message not aligned").  Trust only the
                # Content-Range start byte.
                start = _content_range_start(resp)
                if offset and (start is None or start != offset):
                    raise BhoonidhiError(
                        "DOWNLOAD_RANGE_MISMATCH",
                        f"asked for bytes from {offset}, server sent "
                        f"Content-Range start {start}: refusing to append a "
                        "shifted stream", 206)
                mode = "ab"
            elif code == 200:
                # server ignored Range (or first attempt): write from scratch
                offset = 0
                mode = "wb"
            else:
                raise BhoonidhiError("DOWNLOAD_HTTP_ERROR",
                                     f"unexpected HTTP {code}", code)
            parent = os.path.dirname(os.path.abspath(dest_path))
            if parent:
                os.makedirs(parent, exist_ok=True)
            written = offset
            try:
                with open(dest_path, mode) as fh:
                    for chunk in resp.iter_content(chunk_size=CHUNK_BYTES):
                        if not chunk:
                            continue
                        written += len(chunk)
                        if max_bytes is not None and written > max_bytes:
                            raise BhoonidhiError(
                                "DOWNLOAD_TOO_LARGE",
                                f"exceeded max_bytes={max_bytes}")
                        fh.write(chunk)
            except BhoonidhiError:
                raise
            except Exception as exc:  # noqa: BLE001 -- transient transport
                if attempt >= max_attempts:
                    raise BhoonidhiError(
                        "DOWNLOAD_INTERRUPTED",
                        f"{type(exc).__name__}: {exc} persisted after "
                        f"{attempt} attempts", None) from exc
                offset = (os.path.getsize(dest_path)
                          if os.path.exists(dest_path) else 0)
                self._sleep(retry_wait_s if retry_wait_s is not None
                            else 5.0)
                continue
            digest = hashlib.sha256()
            with open(dest_path, "rb") as fh:
                for chunk in iter(lambda: fh.read(CHUNK_BYTES), b""):
                    digest.update(chunk)
            tele = {"endpoint": "/download", "item_id": item_id,
                    "collection": collection, "http": 200,
                    "attempts": attempt, "bytes": written,
                    "resumed_from_bytes": attempt_offset,
                    "reauth_count": reauths,
                    "sha256": digest.hexdigest(),
                    "seconds": round(self._monotonic() - started, 3),
                    "utc": utc_now()}
            self.telemetry.append(tele)
            return tele


def summarize_features(features, max_items=None):
    """Compact per-feature summaries for census records (ids, dates, Online
    flag, bbox, polarization). Pure data; no credentials involved."""
    feats = features if max_items is None else features[:max_items]
    out = []
    for feat in feats:
        props = feat.get("properties") or {}
        out.append({
            "id": feat.get("id"),
            "collection": feat.get("collection"),
            "datetime": props.get("datetime"),
            "start_datetime": props.get("start_datetime"),
            "end_datetime": props.get("end_datetime"),
            "online": props.get("Online"),
            "polarization": props.get("Polarization"),
            "bbox": feat.get("bbox"),
        })
    return out
