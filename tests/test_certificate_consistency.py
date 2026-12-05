"""Round-13 tests -- the audit certificate must agree with the repo.

Round-6 left a `Credentials: ABSENT` line per target and a
`BLOCKED_NO_CREDENTIALS` outcome in the certificate header while rounds 8-13 all
ingested live data.  These tests keep the header honest: current credential
state, an exact test count that matches the pytest report, and no stale tokens.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CERT = ROOT / "catalog" / "AUDIT_CERTIFICATE.md"
REPORT = ROOT / "outputs" / "pytest_report.txt"


def _cert():
    return CERT.read_text(encoding="utf-8")


def test_no_stale_round6_blocked_header():
    text = _cert()
    assert "- Credentials: **ABSENT**" not in text
    assert "BLOCKED_NO_CREDENTIALS" not in text


def test_header_states_the_current_credential_situation():
    text = _cert()
    assert "Credentials: **PRESENT**" in text
    assert "91acea3bc627" in text          # token fingerprint, never the token


def test_header_carries_the_exact_test_count():
    text = _cert()
    m = re.search(r"^- Tests: \*\*(\d+) passed / (\d+) collected\*\*", text,
                  flags=re.M)
    assert m, "certificate header must state the pytest count"
    passed, collected = int(m.group(1)), int(m.group(2))
    assert passed == collected
    if REPORT.exists():
        report = REPORT.read_text(encoding="utf-8", errors="ignore")
        found = [int(x) for x in re.findall(r"(\d+) passed", report)]
        assert found and found[-1] == passed, (found[-1] if found else None,
                                               passed)


def test_certificate_is_valid_utf8_and_has_round_sections():
    text = _cert()
    assert text.startswith("# SUBTERRA-SAR AUDIT CERTIFICATE")
    for marker in ("<!-- ROUND11:BEGIN -->", "<!-- ROUND12:BEGIN -->",
                   "<!-- ROUND13:BEGIN -->"):
        assert marker in text
