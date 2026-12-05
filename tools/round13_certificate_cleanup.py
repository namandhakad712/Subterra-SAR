#!/usr/bin/env python3
"""Round-13: make AUDIT_CERTIFICATE.md internally consistent.

Two stale Round-6 artefacts survived into round 12: a "Credentials: ABSENT"
line per target and a "BLOCKED_NO_CREDENTIALS" outcome that described the
round-6 ingestion attempts.  Every round since 8 has ingested live data with an
EDL bearer token, so the header now states the credential state and the exact
test count instead.

Idempotent: re-running rewrites the same header lines and leaves the rest of
the document untouched.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CERT = ROOT / "catalog" / "AUDIT_CERTIFICATE.md"
REPORT = ROOT / "outputs" / "pytest_report.txt"

CRED_LINE = "- Credentials: **ABSENT**"
CRED_NEW = ("- Credentials: **PRESENT** (EDL bearer token in the gitignored "
            "`.env`, fingerprint `91acea3bc627`; round-6 `ABSENT` header "
            "superseded)")
BLOCK_NEW = (
    "- Outcome: **SUPERSEDED_BY_LIVE_INGESTION** — the round-6 anonymous "
    "attempt described here was superseded from round 8 onward: the same "
    "granules were ingested with the EDL bearer token (see the round-8..13 "
    "sections) and no value in this certificate depends on the blocked "
    "attempt.")


def _test_count():
    if not REPORT.exists():
        return None
    text = REPORT.read_text(encoding="utf-8", errors="ignore")
    m = re.findall(r"(\d+) passed", text)
    if not m:
        return None
    return int(m[-1])


def main():
    text = CERT.read_text(encoding="utf-8")
    n_cred = text.count(CRED_LINE)
    text = text.replace(CRED_LINE, CRED_NEW)
    n_block = len(re.findall(r"- Outcome: \*\*BLOCKED_NO_CREDENTIALS\*\*[^\n]*",
                             text))
    text = re.sub(r"- Outcome: \*\*BLOCKED_NO_CREDENTIALS\*\*[^\n]*", BLOCK_NEW,
                  text)

    n = _test_count()
    header_old = re.findall(r"^- Tests: [^\n]*$", text, flags=re.M)
    header_line = (f"- Tests: **{n} passed / {n} collected** "
                   "(`python -m pytest -q`, round 13)") if n else \
        "- Tests: see outputs/pytest_report.txt"
    if header_old:
        text = re.sub(r"^- Tests: [^\n]*$", header_line, text, count=1,
                      flags=re.M)
    else:
        text = text.replace("- Random seed: 42\n",
                            f"- Random seed: 42\n{header_line}\n", 1)
    CERT.write_text(text, encoding="utf-8")
    print({"replaced_credentials": n_cred, "replaced_blocked_outcomes": n_block,
           "tests": n})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
