"""Offline unit tests for the Bhoonidhi client (fake transport, no network).

Contract under test (Bhoonidhi Data Access SIS,
https://bhoonidhi.nrsc.gov.in/bhoonidhi-api/):
- POST /auth/token body {"userId", "password", "grant_type": "password"}
- STAC POST /data/search with cql2-json Online filter + next-link pagination
- GET /download paced + streamed; 412/429 wait-and-retry; 404 fatal
- credentials NEVER leak into telemetry or exception text
"""
import hashlib
import json

import pytest

from subterra_sar.ingest.bhoonidhi import (  # noqa: E402
    BhoonidhiClient,
    BhoonidhiError,
    NISAR_SSAR_GCOV,
)

USER = "bhoonidhiuser"
PWD = "SECRET_PWD_123"  # distinctive sentinel; must never appear in output
TOKEN_JSON = {"userId": USER, "access_token": "ACC", "token_type": "Bearer",
              "expires_in": 1200, "refresh_token": "REF"}


class FakeResponse:
    def __init__(self, status_code=200, json_data=None, chunks=()):
        self.status_code = status_code
        self._json = json_data
        self._chunks = list(chunks)

    def json(self):
        if self._json is None:
            raise ValueError("no json body")
        return self._json

    def iter_content(self, chunk_size=None):
        yield from self._chunks


class FakeTransport:
    """FIFO response queue; `handler` overrides for stateful routing."""

    def __init__(self, responses=()):
        self.responses = list(responses)
        self.requests = []
        self.handler = None

    def _respond(self, method, url, body, headers):
        if self.handler is not None:
            return self.handler(method, url, body, headers)
        return self.responses.pop(0)

    def post(self, url, json=None, headers=None, timeout=None):
        self.requests.append({"method": "POST", "url": url, "json": json,
                               "headers": dict(headers or {}),
                               "timeout": timeout})
        return self._respond("POST", url, json, headers)

    def get(self, url, headers=None, stream=False, timeout=None):
        self.requests.append({"method": "GET", "url": url,
                               "headers": dict(headers or {}),
                               "stream": stream, "timeout": timeout})
        return self._respond("GET", url, None, headers)


def make_client(handler=None, responses=(), clock=None):
    sleeps = []
    state = {"t": 0.0}

    def monotonic():
        return state["t"]

    def sleep(seconds):
        sleeps.append(seconds)
        state["t"] += seconds

    transport = FakeTransport(responses)
    if handler is not None:
        transport.handler = handler
    client = BhoonidhiClient(transport=transport, sleep=sleep,
                             monotonic=monotonic)
    return client, transport, sleeps, state


# --------------------------------------------------------------------- auth
def test_auth_sends_spec_body_and_stores_tokens():
    client, transport, _, _ = make_client(
        responses=[FakeResponse(200, TOKEN_JSON)])
    client.authenticate(USER, PWD)
    req = transport.requests[0]
    assert req["url"].endswith("/auth/token")
    assert req["json"] == {"userId": USER, "password": PWD,
                           "grant_type": "password"}
    assert client.authenticated
    assert client._refresh_token == "REF"


def test_auth_403_maps_to_max_sessions_and_hides_password():
    client, _, _, _ = make_client(responses=[FakeResponse(403)])
    with pytest.raises(BhoonidhiError) as excinfo:
        client.authenticate(USER, PWD)
    assert excinfo.value.code == "AUTH_MAX_SESSIONS"
    assert PWD not in str(excinfo.value)


def test_search_requires_authentication():
    client, _, _, _ = make_client()
    with pytest.raises(BhoonidhiError) as excinfo:
        client.search(["NISAR_SSAR_GCOV"])
    assert excinfo.value.code == "NOT_AUTHENTICATED"


# ------------------------------------------------------------------- search
def test_search_sends_stac_body_with_online_filter_and_bearer():
    client, transport, _, _ = make_client(responses=[
        FakeResponse(200, TOKEN_JSON),
        FakeResponse(200, {"type": "FeatureCollection",
                          "features": [], "links": []}),
    ])
    client.authenticate(USER, PWD)
    features, tele = client.search(
        [NISAR_SSAR_GCOV], bbox=(70.35, 26.65, 71.15, 27.35),
        datetime_range="2026-07-01T00:00:00Z/2026-11-30T23:59:59Z",
        online_only=True)
    assert features == []
    assert tele["status"] == "OK" and tele["returned"] == 0
    req = transport.requests[1]
    assert req["url"].endswith("/data/search")
    assert req["headers"]["Authorization"] == "Bearer ACC"
    body = req["json"]
    assert body["collections"] == ["NISAR_SSAR_GCOV"]
    assert body["bbox"] == [70.35, 26.65, 71.15, 27.35]
    assert body["datetime"] == "2026-07-01T00:00:00Z/2026-11-30T23:59:59Z"
    assert body["filter"] == {"args": [{"property": "Online"}, "Y"],
                              "op": "eq"}
    assert body["filter-lang"] == "cql2-json"


def test_search_paginates_via_next_links():
    pages = [{"type": "FeatureCollection", "features": [{"id": "a"}],
              "links": [{"rel": "next",
                         "href": "https://bhoonidhi-api.nrsc.gov.in/data/search?token=xyz"}]},
             {"type": "FeatureCollection", "features": [{"id": "b"}],
              "links": []}]
    calls = {"n": 0}

    def handler(method, url, body, headers):
        if url.endswith("/auth/token"):
            return FakeResponse(200, TOKEN_JSON)
        resp = FakeResponse(200, pages[calls["n"]])
        calls["n"] += 1
        return resp

    client, transport, _, _ = make_client(handler=handler)
    client.authenticate(USER, PWD)
    features, tele = client.search([NISAR_SSAR_GCOV], online_only=False)
    assert [f["id"] for f in features] == ["a", "b"]
    assert tele["pages"] == 2 and tele["returned"] == 2
    # the second search request went to the rel="next" URL
    assert transport.requests[2]["url"].endswith("/data/search?token=xyz")


def test_search_never_raises_on_http_error():
    client, _, _, _ = make_client(responses=[
        FakeResponse(200, TOKEN_JSON), FakeResponse(500)])
    client.authenticate(USER, PWD)
    features, tele = client.search([NISAR_SSAR_GCOV])
    assert features == []
    assert tele["status"] == "HTTP_500"
    assert tele["returned"] == 0


def test_search_nisar_sband_uses_ssar_gcov_collection():
    client, transport, _, _ = make_client(responses=[
        FakeResponse(200, TOKEN_JSON),
        FakeResponse(200, {"type": "FeatureCollection", "features": [],
                          "links": []})])
    client.authenticate(USER, PWD)
    client.search_nisar_sband((70.35, 26.65, 71.15, 27.35))
    body = transport.requests[1]["json"]
    assert body["collections"] == ["NISAR_SSAR_GCOV"]
    assert body["filter"]["args"][1] == "Y"


# ----------------------------------------------------------------- download
def test_download_streams_sha256_and_writes_file(tmp_path):
    payload = b"abcdefgh" * 1000

    def handler(method, url, body, headers):
        if url.endswith("/auth/token"):
            return FakeResponse(200, TOKEN_JSON)
        return FakeResponse(200, chunks=[payload[:3000], payload[3000:]])

    client, transport, _, _ = make_client(handler=handler)
    client.authenticate(USER, PWD)
    dest = tmp_path / "granule.h5"
    tele = client.download("ITEM1", NISAR_SSAR_GCOV, str(dest))
    assert dest.read_bytes() == payload
    assert tele["bytes"] == len(payload)
    assert tele["sha256"] == hashlib.sha256(payload).hexdigest()
    req = transport.requests[-1]
    assert "/download?" in req["url"]
    assert "id=ITEM1" in req["url"]
    assert "collection=NISAR_SSAR_GCOV" in req["url"]
    assert req["headers"]["Authorization"] == "Bearer ACC"


def test_download_pacing_enforced_between_requests(tmp_path):
    payload = b"0123456789"

    def handler(method, url, body, headers):
        if url.endswith("/auth/token"):
            return FakeResponse(200, TOKEN_JSON)
        return FakeResponse(200, chunks=[payload])

    client, _, sleeps, clock = make_client(handler=handler)
    client.authenticate(USER, PWD)
    clock["t"] = 100.0
    client.download("A", NISAR_SSAR_GCOV, str(tmp_path / "a.h5"))
    assert sleeps == []          # first download: no wait
    clock["t"] = 105.0           # only 5 s since last download request
    client.download("B", NISAR_SSAR_GCOV, str(tmp_path / "b.h5"))
    # must have waited >= 31 - 5 = 26 s before the second request
    assert any(s >= 25.9 for s in sleeps)


def test_download_412_waits_then_retries(tmp_path):
    calls = {"n": 0}

    def handler(method, url, body, headers):
        if url.endswith("/auth/token"):
            return FakeResponse(200, TOKEN_JSON)
        calls["n"] += 1
        if calls["n"] == 1:
            return FakeResponse(412)
        return FakeResponse(200, chunks=[b"DATA"])

    client, _, sleeps, _ = make_client(handler=handler)
    client.authenticate(USER, PWD)
    tele = client.download("X", NISAR_SSAR_GCOV, str(tmp_path / "x.h5"))
    assert tele["bytes"] == 4
    assert tele["attempts"] == 2
    assert calls["n"] == 2
    assert any(s >= 34.9 for s in sleeps)  # 412 -> documented wait


def test_download_404_product_not_online_is_fatal(tmp_path):
    def handler(method, url, body, headers):
        if url.endswith("/auth/token"):
            return FakeResponse(200, TOKEN_JSON)
        return FakeResponse(404)

    client, _, _, _ = make_client(handler=handler)
    client.authenticate(USER, PWD)
    with pytest.raises(BhoonidhiError) as excinfo:
        client.download("Y", NISAR_SSAR_GCOV, str(tmp_path / "y.h5"))
    assert excinfo.value.code == "PRODUCT_NOT_ONLINE"


# ------------------------------------------------------------ no leak rule
def test_credentials_never_leak_into_telemetry_or_errors(tmp_path):
    errors = []

    def handler(method, url, body, headers):
        if url.endswith("/auth/token"):
            return FakeResponse(200, TOKEN_JSON)
        if url.endswith("/data/search"):
            return FakeResponse(500)
        return FakeResponse(404)

    client, _, _, _ = make_client(handler=handler)
    client.authenticate(USER, PWD)
    try:
        client.search([NISAR_SSAR_GCOV])
        client.download("Z", NISAR_SSAR_GCOV, str(tmp_path / "z.h5"))
    except BhoonidhiError as exc:
        errors.append(str(exc))
    blob = json.dumps(client.telemetry, default=str) + " ".join(errors)
    assert PWD not in blob
    assert USER not in blob      # not even the userId is recorded
    assert "SECRET_PWD_123" not in blob
