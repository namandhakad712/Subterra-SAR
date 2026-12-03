"""Round-11 tests -- Bhoonidhi resume across an expired bearer token (R11M6).

A multi-GB DHNA transfer hit HTTP 401 at ~4 GB and the partial file was lost, so
the sweep could never finish inside one auth window.  These tests pin the two
behaviours that fix it: a 401 with a ``reauth`` callback refreshes and RESUMES,
and a 401 without one fails with a named error instead of a generic one.
"""
from __future__ import annotations

import hashlib

import pytest

from subterra_sar.ingest.bhoonidhi import BhoonidhiClient, BhoonidhiError


class _Resp:
    def __init__(self, status, chunks=(), payload=None, content_range=None):
        self.status_code = status
        self._chunks = list(chunks)
        self._payload = payload or {}
        self.headers = {}
        if content_range is not None:
            self.headers["Content-Range"] = content_range

    def iter_content(self, chunk_size=1):
        for c in self._chunks:
            yield c

    def json(self):
        return self._payload


class _AuthTransport:
    """First download request returns 401, the next returns 206 with data."""

    def __init__(self, partial=b"", rest=b"tail-bytes"):
        self.partial = partial
        self.rest = rest
        self.gets = []
        self.posts = 0
        self.offset = len(partial)

    def get(self, url, headers=None, stream=True, timeout=None):
        self.gets.append(dict(headers or {}))
        if len(self.gets) == 1:
            return _Resp(401)
        start = 0
        rng = (headers or {}).get("Range")
        if rng:
            start = int(rng.split("=", 1)[1].rstrip("-"))
        end = start + len(self.rest) - 1
        return _Resp(206, chunks=[self.rest],
                     content_range=f"bytes {start}-{end}/999")

    def post(self, url, json=None, headers=None, timeout=None):
        self.posts += 1
        return _Resp(200, payload={"access_token": "fresh", "expires_in": 3600})


def test_401_reauth_resumes_from_offset(tmp_path):
    dest = tmp_path / "granule.h5"
    head = b"head-bytes"
    dest.write_bytes(head)
    tr = _AuthTransport()
    client = BhoonidhiClient(transport=tr, sleep=lambda *_: None)
    client.authenticate("user", "pw")
    calls = {"n": 0}

    def reauth():
        calls["n"] += 1
        client.authenticate("user", "pw")

    tele = client.download("ITEM", "NISAR_SSAR_GCOV", str(dest), reauth=reauth)

    assert calls["n"] == 1
    assert tele["reauth_count"] == 1
    assert tele["resumed_from_bytes"] == len(head)
    assert dest.read_bytes() == head + tr.rest
    assert tele["sha256"] == hashlib.sha256(head + tr.rest).hexdigest()
    # the second attempt must have asked for the remaining range
    assert tr.gets[1]["Range"] == f"bytes={len(head)}-"


def test_401_without_reauth_is_a_named_error(tmp_path):
    dest = tmp_path / "granule.h5"
    dest.write_bytes(b"abc")
    client = BhoonidhiClient(transport=_AuthTransport(), sleep=lambda *_: None)
    client.authenticate("user", "pw")
    with pytest.raises(BhoonidhiError) as exc:
        client.download("ITEM", "NISAR_SSAR_GCOV", str(dest))
    assert "DOWNLOAD_AUTH_EXPIRED" in str(exc.value)
    # the partial file must NOT be removed by the client
    assert dest.read_bytes() == b"abc"


def test_shifted_206_is_refused_not_appended(tmp_path):
    """R11M8: a 206 whose Content-Range starts at 0 is the WHOLE object.

    Appending it to a partial yields a file of the right length whose head is
    duplicated -- an HDF5 that will not open ("message not aligned").  The
    client must refuse before writing a byte.
    """
    dest = tmp_path / "granule.h5"
    head = b"head-bytes"
    dest.write_bytes(head)

    class Shifted(_AuthTransport):
        def get(self, url, headers=None, stream=True, timeout=None):
            self.gets.append(dict(headers or {}))
            return _Resp(206, chunks=[b"whole-object"],
                         content_range="bytes 0-11/12")

    client = BhoonidhiClient(transport=Shifted(), sleep=lambda *_: None)
    client.authenticate("user", "pw")
    with pytest.raises(BhoonidhiError) as exc:
        client.download("ITEM", "NISAR_SSAR_GCOV", str(dest), max_attempts=1)
    assert "DOWNLOAD_RANGE_MISMATCH" in str(exc.value)
    assert dest.read_bytes() == head          # nothing appended


def test_reauth_is_not_attempted_forever(tmp_path):
    class Always401(_AuthTransport):
        def get(self, url, headers=None, stream=True, timeout=None):
            self.gets.append(dict(headers or {}))
            return _Resp(401)

    dest = tmp_path / "granule.h5"
    dest.write_bytes(b"x")
    client = BhoonidhiClient(transport=Always401(), sleep=lambda *_: None)
    client.authenticate("user", "pw")
    calls = {"n": 0}

    def reauth():
        calls["n"] += 1

    with pytest.raises(BhoonidhiError):
        client.download("ITEM", "NISAR_SSAR_GCOV", str(dest),
                        max_attempts=3, reauth=reauth)
    assert calls["n"] <= 2
    assert dest.read_bytes() == b"x"
