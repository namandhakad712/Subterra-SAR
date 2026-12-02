"""Round-10 tests -- Agent 7 claim verification (offline, injected HTTP)."""
from __future__ import annotations

import json

from subterra_sar.research.claims import (
    Claim,
    crossref_works,
    openalex_works,
    verify_claim,
    write_claims,
)


def _crossref_payload(title, abstract, doi="10.1/x", year=1986):
    return {"message": {"items": [
        {"DOI": doi, "title": [title], "abstract": abstract,
         "issued": {"date-parts": [[year]]},
         "container-title": ["Science"]},
    ]}}


def test_crossref_parses_metadata():
    def fake(url, params, timeout):
        assert "crossref" in url
        return _crossref_payload("Radar echoes", "<jats:p>imaged to 1.5 m</jats:p>")

    works = crossref_works("q", request_fn=fake)
    assert works[0]["doi"] == "10.1/x"
    assert works[0]["year"] == 1986
    assert "1.5 m" in works[0]["abstract"]       # jats tags stripped


def test_openalex_rebuilds_abstract_from_inverted_index():
    def fake(url, params, timeout):
        return {"results": [{
            "doi": "https://doi.org/10.1/y", "title": "Radar rivers",
            "publication_year": 1986,
            "abstract_inverted_index": {"calcrete": [0], "fill": [1]},
            "primary_location": {"source": {"display_name": "Science"}},
        }]}

    works = openalex_works("q", request_fn=fake)
    assert works[0]["abstract"] == "calcrete fill"
    assert works[0]["doi"] == "10.1/y"


def test_claim_verified_only_when_bound_is_literal():
    def fake(url, params, timeout):
        if "crossref" in url:
            return _crossref_payload("Radar", "penetration to 1.5 m in dry sand")
        return {"results": []}

    c = verify_claim(Claim("c1", "depth", "1.5", "q"), request_fn=fake)
    assert c.status == "VERIFIED"
    assert c.evidence[0]["doi"] == "10.1/x"


def test_claim_unverified_when_bound_absent():
    def fake(url, params, timeout):
        if "crossref" in url:
            return _crossref_payload("Radar", "no numeric bound here")
        return {"results": []}

    c = verify_claim(Claim("c2", "depth", "1.5", "q"), request_fn=fake)
    assert c.status == "UNVERIFIED"
    assert "body/table extraction required" in c.evidence[0]["note"]


def test_lookup_failure_is_not_a_verdict():
    def boom(url, params, timeout):
        raise RuntimeError("HTTP 503")

    c = verify_claim(Claim("c3", "depth", "1.5", "q"), request_fn=boom)
    assert c.status == "LOOKUP_FAILED"
    assert c.status not in ("VERIFIED", "UNVERIFIED")


def test_claims_jsonl_roundtrip_and_manifest(tmp_path):
    out = tmp_path / "verified_claims.jsonl"
    claims = [Claim("a", "s", "1.5", "q"), Claim("b", "s", "calcrete", "q")]
    claims[0].status = "VERIFIED"
    digest = write_claims(claims, out)
    assert len(digest) == 64
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert [r["claim_id"] for r in rows] == ["a", "b"]
    man = json.loads((tmp_path / "verified_claims.jsonl.manifest.json")
                     .read_text(encoding="utf-8"))
    assert man["n_claims"] == 2 and man["n_verified"] == 1
    assert "no full-text parsing" in man["scope"]
