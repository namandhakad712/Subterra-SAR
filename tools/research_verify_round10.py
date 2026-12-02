#!/usr/bin/env python3
"""Round-10 Agent 7 -- verify the literature bounds the pipeline depends on.

Runs the closed-book lookup (CrossRef + OpenAlex metadata) for the claim set
in `subterra_sar.research.claims.ROUND10_CLAIMS` and writes
`docs/verified_claims.jsonl` (+ SHA-256 manifest).

Honesty rule: a claim is VERIFIED only when a retrieved title/abstract
literally contains the asserted bound. Anything else is [UNVERIFIED] and
says so; a network outage is LOOKUP_FAILED, never a verdict. Metadata-only
scope is recorded in the manifest (no full-PDF parsing in this pass).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from subterra_sar.research.claims import (  # noqa: E402
    ROUND10_CLAIMS,
    verify_claim,
    write_claims,
)


def main() -> int:
    out = ROOT / "docs" / "verified_claims.jsonl"
    claims = [verify_claim(c) for c in ROUND10_CLAIMS]
    digest = write_claims(claims, out)
    print(json.dumps({
        "artifact": str(out.relative_to(ROOT)),
        "sha256": digest,
        "claims": [{"id": c.claim_id, "status": c.status,
                    "bound": c.bound} for c in claims],
        "n_verified": sum(1 for c in claims if c.status == "VERIFIED"),
        "n_total": len(claims),
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
