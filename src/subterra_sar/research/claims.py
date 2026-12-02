"""Agent 7 -- literature / ground-truth claim verification (provenance-locked).

Round-9 shipped a 31-source review (docs/literature_review.md) whose numeric
bounds were carried from parametric memory. Agent 7 replaces that with a
CLOSED-BOOK pipeline: every bound is looked up against live CrossRef /
OpenAlex metadata, and a claim is marked VERIFIED only when the retrieved
title/abstract LITERALLY contains the bound being asserted. Everything else
is [UNVERIFIED] -- by construction, never by omission.

Scope honesty: this module reads bibliographic METADATA (title, abstract,
DOI, year). It does not download or parse full PDFs; a bound that only
appears in a paper's body/table therefore stays UNVERIFIED here and must be
resolved by a human or by a MinerU full-text pass. That limit is recorded in
every output.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

CROSSREF_URL = "https://api.crossref.org/works"
OPENALEX_URL = "https://api.openalex.org/works"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Claim:
    claim_id: str
    statement: str
    bound: str                    # the literal number/text that must appear
    query: str
    status: str = "UNVERIFIED"
    evidence: list = field(default_factory=list)
    retrieved_utc: str = field(default_factory=utc_now)
    source_scope: str = "bibliographic_metadata_only"

    def to_dict(self):
        return asdict(self)


def _get_json(url, params, request_fn, timeout=25):
    """Fetch JSON via an injectable request_fn (tests stay offline)."""
    if request_fn is not None:
        return request_fn(url, params, timeout)
    import requests
    r = requests.get(url, params=params, timeout=timeout,
                     headers={"User-Agent": "subterra-sar-agent7/1.0 "
                                            "(mailto:noreply@example.org)"})
    r.raise_for_status()
    return r.json()


def crossref_works(query, rows=5, request_fn=None):
    data = _get_json(CROSSREF_URL,
                     {"query.bibliographic": query, "rows": rows}, request_fn)
    out = []
    for it in (data.get("message", {}) or {}).get("items", []) or []:
        out.append({
            "source": "crossref",
            "doi": it.get("DOI"),
            "title": " ".join(it.get("title") or []),
            "abstract": re.sub(r"<[^>]+>", " ", it.get("abstract") or ""),
            "year": ((it.get("issued") or {}).get("date-parts") or [[None]])[0][0],
            "container": " ".join(it.get("container-title") or []),
        })
    return out


def openalex_works(query, rows=5, request_fn=None):
    data = _get_json(OPENALEX_URL,
                     {"search": query, "per-page": rows}, request_fn)
    out = []
    for it in data.get("results", []) or []:
        inv = it.get("abstract_inverted_index") or {}
        abstract = " ".join(
            word for word, _ in sorted(
                ((w, p) for w, ps in inv.items() for p in ps),
                key=lambda t: t[1])) if inv else ""
        raw_doi = it.get("doi") or ""
        out.append({
            "source": "openalex",
            "doi": raw_doi.replace("https://doi.org/", "") or None,
            "title": it.get("title") or "",
            "abstract": abstract,
            "year": it.get("publication_year"),
            "container": ((it.get("primary_location") or {}).get("source")
                          or {}).get("display_name"),
        })
    return out


def _contains_bound(work, bound):
    hay = f"{work.get('title','')} {work.get('abstract','')}".lower()
    return bound.lower() in hay


def verify_claim(claim, request_fn=None, rows=8):
    """Look the claim up and mark it VERIFIED / UNVERIFIED / LOOKUP_FAILED."""
    try:
        works = (crossref_works(claim.query, rows=rows, request_fn=request_fn)
                 + openalex_works(claim.query, rows=rows, request_fn=request_fn))
    except Exception as exc:  # noqa: BLE001 -- an outage is not a verdict
        claim.status = "LOOKUP_FAILED"
        claim.evidence = [{"error": f"{type(exc).__name__}: {exc}"}]
        return claim
    hits = [w for w in works if w.get("doi") and _contains_bound(w, claim.bound)]
    if hits:
        claim.status = "VERIFIED"
        claim.evidence = hits[:3]
    else:
        claim.status = "UNVERIFIED"
        claim.evidence = [{
            "note": (f"no retrieved title/abstract literally contains "
                     f"{claim.bound!r}; body/table extraction required"),
            "n_works_considered": len(works),
            "nearest": [(w.get("title"), w.get("year"), w.get("doi"))
                        for w in works[:3]],
        }]
    return claim


def write_claims(claims, path):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        for c in claims:
            fh.write(json.dumps(c.to_dict(), sort_keys=True) + "\n")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    Path(str(p) + ".manifest.json").write_text(json.dumps({
        "artifact": p.name,
        "sha256": digest,
        "utc": utc_now(),
        "n_claims": len(claims),
        "n_verified": sum(1 for c in claims if c.status == "VERIFIED"),
        "scope": "bibliographic metadata (title/abstract/DOI) only; "
                 "no full-text parsing in this pass",
        "agent": "Agent 7 (research verification)",
    }, indent=1, sort_keys=True) + "\n")
    return digest


ROUND10_CLAIMS = [
    Claim("schaber1986_depth",
          "SIR-B radar imaging depth in dry sand is about 1.5 m (0.25-0.5 "
          "skin depth), the basis of the 3.5-9.5 dB penetration band.",
          "1.5", "Schaber 1986 radar echoes buried channels Sahara SIR-B"),
    Claim("mccauley1986_rr",
          "SIR-A radar rivers in the eastern Sahara show both dark "
          "unconsolidated fill and bright calcrete-cemented reaches.",
          "calcrete", "McCauley 1986 radar rivers eastern Sahara SIR-A"),
    Claim("cloude1997_ha",
          "Polarimetric entropy H and mean alpha angle classify surface, "
          "dipole and volume scattering.",
          "entropy", "Cloude Pottier 1997 entropy alpha decomposition"),
    Claim("kar2020_saraswati",
          "The buried Saraswati palaeo-valley passes Anupgarh-Khajuwala-"
          "Tanot-Shahgarh in the Thar.",
          "Anupgarh", "Kar 2020 Saraswati palaeo-valley Thar Jaisalmer"),
]
