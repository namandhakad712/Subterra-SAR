"""Round-10 tests -- resumable Bhoonidhi download (large S-band granules).

Motivation (real failure, 2026-12-01): the same-pass S-band granule
`NISAR_S2_PR_GCOV_034_164_D_075_2500_CRNA` is ~GB-scale; the round-6 client
died at ~947 MB with `Read timed out` and the partially written file was
discarded, so the L+S fusion could not run. The client must resume a
truncated transfer with an HTTP Range request instead of starting over.

Contract:
- a mid-stream network error retries with `Range: bytes=<on-disk size>-`;
- a 206 appends (never duplicates), a 200 restarts cleanly;
- the final SHA-256 is of the WHOLE file;
- attempts and resumed bytes are recorded in telemetry;
- 404 stays fatal (PRODUCT_NOT_ONLINE).
"""
import hashlib

import pytest

from subterra_sar.ingest.bhoonidhi import (
    BhoonidhiClient,
    BhoonidhiError,
    NISAR_SSAR_GCOV,
)

PAYLOAD = b"".join(bytes([i % 256]) * 1024 for i in range(8))  # 8 KiB


class Resp:
    def __init__(self, status_code=200, chunks=(), fail_after=None,
                 content_range=None):
        self.status_code = status_code
        self._chunks = list(chunks)
        self._fail_after = fail_after
        # R11M8: a resume is only trustworthy when the server states the
        # Content-Range start byte; the real gateway always sends it on a 206
        self.headers = {}
        if content_range is not None:
            self.headers["Content-Range"] = content_range

    def iter_content(self, chunk_size=None):
        for i, c in enumerate(self._chunks):
            if self._fail_after is not None and i == self._fail_after:
                raise ConnectionError("Read timed out.")
            yield c


class Transport:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def post(self, url, json=None, headers=None, timeout=None):
        return Resp(200, [], json_data=None)

    def get(self, url, headers=None, stream=False, timeout=None):
        self.calls.append({"url": url, "headers": dict(headers or {})})
        r = self.responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def _client(responses):
    t = Transport(responses)
    c = BhoonidhiClient(transport=t, sleep=lambda s: None,
                        monotonic=lambda: 0.0)
    c._access_token = "T"  # auth already established for these tests
    c._refresh_token = "R"
    return c, t


def test_resume_after_midstream_timeout(tmp_path):
    dest = tmp_path / "s.h5"
    # first attempt: 4 KiB written, then the read times out on the 3rd chunk
    resp1 = Resp(200, chunks=[PAYLOAD[:2048], PAYLOAD[2048:4096],
                              PAYLOAD[4096:]], fail_after=2)
    # second attempt: server honours Range -> 206 with the remaining bytes
    resp2 = Resp(206, chunks=[PAYLOAD[4096:]],
                 content_range="bytes 4096-8191/8192")
    client, transport = _client([resp1, resp2])

    tele = client.download("ITEM", NISAR_SSAR_GCOV, str(dest))

    assert dest.read_bytes() == PAYLOAD
    assert tele["attempts"] == 2
    assert tele["resumed_from_bytes"] == 4096
    assert tele["sha256"] == hashlib.sha256(PAYLOAD).hexdigest()
    assert transport.calls[1]["headers"]["Range"] == "bytes=4096-"


def test_server_ignoring_range_restarts_cleanly(tmp_path):
    dest = tmp_path / "s.h5"
    dest.write_bytes(PAYLOAD[:4096])            # partial from a killed run
    resp = Resp(200, chunks=[PAYLOAD])          # server ignores Range
    client, _ = _client([resp])

    tele = client.download("ITEM", NISAR_SSAR_GCOV, str(dest), resume=True)

    assert dest.read_bytes() == PAYLOAD          # no duplication
    assert tele["resumed_from_bytes"] == 4096    # requested, then restarted
    assert tele["sha256"] == hashlib.sha256(PAYLOAD).hexdigest()


def test_persistent_failure_raises_typed_error(tmp_path):
    dest = tmp_path / "s.h5"
    responses = [Resp(200, chunks=[PAYLOAD[:1024], PAYLOAD[1024:2048]],
                      fail_after=1)] * 3
    client, _ = _client(responses)
    with pytest.raises(BhoonidhiError) as ei:
        client.download("ITEM", NISAR_SSAR_GCOV, str(dest), max_attempts=3)
    assert ei.value.code == "DOWNLOAD_INTERRUPTED"


def test_404_remains_fatal(tmp_path):
    client, _ = _client([Resp(404)])
    with pytest.raises(BhoonidhiError) as ei:
        client.download("ITEM", NISAR_SSAR_GCOV, str(tmp_path / "s.h5"))
    assert ei.value.code == "PRODUCT_NOT_ONLINE"
