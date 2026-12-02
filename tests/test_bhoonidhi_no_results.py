"""Round-10b test -- Bhoonidhi's 404 "NO RESULTS FOUND" is an empty census.

The client treated every non-200 as a query failure, so the round-10 Sahara
census recorded "search request failed" for a response that actually *is* the
service's zero-result answer. That made a real "no granules over this AOI"
result indistinguishable from a broken query -- an evidence-integrity bug.
"""
import json

from subterra_sar.ingest.bhoonidhi import BhoonidhiClient, NISAR_SSAR_GCOV

NO_RESULTS_BODY = json.dumps({
    "ErrorCode": "404",
    "Description": "NO RESULTS FOUND",
    "Action": "No results found. Please modify the inputs and try again.",
})


class Resp:
    def __init__(self, status_code, text=""):
        self.status_code = status_code
        self.text = text

    def json(self):
        return json.loads(self.text)


class Transport:
    def __init__(self, responses):
        self.responses = list(responses)

    def post(self, url, json=None, headers=None, timeout=None):
        return self.responses.pop(0)

    def get(self, url, headers=None, stream=False, timeout=None):
        raise AssertionError("no download expected")


def _client(responses):
    return BhoonidhiClient(transport=Transport(responses),
                           sleep=lambda s: None, monotonic=lambda: 0.0)


def test_404_no_results_found_is_an_empty_census():
    c = _client([Resp(404, NO_RESULTS_BODY)])
    c._access_token = "T"
    feats, tele = c.search([NISAR_SSAR_GCOV], bbox=[30.4, 17.85, 31.1, 18.4],
                           datetime_range="2026-09-01T00:00:00Z/"
                                          "2026-12-01T23:59:59Z")
    assert feats == []
    assert tele["status"] == "NO_RESULTS_FOUND"
    assert tele["http"] == 404
    assert tele["error"] is None


def test_other_http_errors_still_count_as_failures():
    c = _client([Resp(500, '{"ErrorCode":"500","Description":"boom"}')])
    c._access_token = "T"
    feats, tele = c.search([NISAR_SSAR_GCOV])
    assert feats == []
    assert tele["status"] == "HTTP_500"
    assert tele["error"]
