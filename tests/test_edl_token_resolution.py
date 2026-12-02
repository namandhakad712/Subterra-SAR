"""Round-10b test -- EDL token resolution must not depend on shell exports.

Real failure: a `--stage l` run in a fresh shell went out unauthenticated
because the token was only in the gitignored `.env`, and ASF answered with a
bare HTTP 400 that looked like a broken granule.
"""
import os

from subterra_sar.ingest.asf_stream import (
    edl_token_fingerprint,
    get_edl_bearer_token,
)


def test_env_var_wins(monkeypatch):
    monkeypatch.setenv("SUBTERRA_EDL_TOKEN", "envtok")
    assert get_edl_bearer_token() == "envtok"


def test_env_only_without_explicit_file(monkeypatch):
    """Library purity: no implicit repo .env lookup (would make unit tests and
    the blocked-without-token contract depend on the working tree)."""
    monkeypatch.delenv("SUBTERRA_EDL_TOKEN", raising=False)
    monkeypatch.delenv("EARTHDATA_TOKEN", raising=False)
    assert get_edl_bearer_token() is None


def test_env_file_fallback_when_explicitly_given(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBTERRA_EDL_TOKEN", raising=False)
    monkeypatch.delenv("EARTHDATA_TOKEN", raising=False)
    env = tmp_path / ".env"
    env.write_text('BHOO_USERNAME=x\nSUBTERRA_EDL_TOKEN="filetok"\n',
                   encoding="utf-8")
    assert get_edl_bearer_token(env_file=env) == "filetok"


def test_absent_everywhere_is_none(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBTERRA_EDL_TOKEN", raising=False)
    monkeypatch.delenv("EARTHDATA_TOKEN", raising=False)
    empty = tmp_path / "nope.env"
    assert get_edl_bearer_token(env_file=empty) is None


def test_fingerprint_is_stable_and_not_the_value():
    assert edl_token_fingerprint("abc") == edl_token_fingerprint("abc")
    assert "abc" not in edl_token_fingerprint("abc")
    assert len(edl_token_fingerprint("abc")) == 12
