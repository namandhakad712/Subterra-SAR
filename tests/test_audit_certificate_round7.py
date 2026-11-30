"""Audit-certificate round-7 section tests (TDD).

The certificate must render the round-7 records (same-pass L/S delta,
Gate 2.5 GLO-30 orientation field, S-band prior re-estimate) whenever the
run manifest carries them, and stay unchanged when it does not.
"""
from subterra_sar.audit.truth_verifier import build_audit_certificate


MANIFEST = {
    "run_id": "R7TEST", "started_utc": "2026-11-30T00:00:00Z", "seed": 42,
    "software_manifest_sha256": "0" * 64,
    "targets": {},
    "round7": {
        "ls_delta": {
            "status": "OK",
            "l_granule": "NISAR_L2_PR_GCOV_033_164_D_075",
            "s_granule": "NISAR_S2_PR_GCOV_033_164_D_075",
            "l_utc": "2026-10-23T14:05:21Z", "s_utc": "2026-10-23T14:05:20Z",
            "delta_seconds": 1, "offset_db": -3.523,
            "raw_components": 123, "n_candidates": 0, "n_screened": 0,
            "fixed_minus16_fraction": 0.187, "adaptive_fraction": 0.025,
        },
        "glo30_orientation": {
            "valid_fraction": 0.8948,
            "crest_azimuth_modes_deg": [20.25],
            "wavelength_m": 3837.8,
            "crest_skeleton_lines": 172,
        },
        "sband_inscene": {
            "scene_median_db": -13.57, "prior_delta_db": 4.43,
        },
    },
}


def _render(manifest, tmp_path):
    out = tmp_path / "AUDIT_CERTIFICATE.md"
    build_audit_certificate(manifest, out)
    return out.read_text()


def test_cert_renders_round7_section(tmp_path):
    text = _render(MANIFEST, tmp_path)
    assert "## 1c. Round-7 records" in text
    assert "same-pass L/S delta_sigma_sub" in text.lower() or \
        "same-pass l/s delta_sigma_sub" in text.lower()
    assert "NISAR_L2_PR_GCOV_033_164_D_075" in text
    assert "compact-pol RHRH->HH" in text
    assert "123 raw components -> 0 candidates" in text
    assert "20.25" in text
    assert "-13.57" in text


def test_cert_without_round7_omits_section(tmp_path):
    manifest = dict(MANIFEST)
    manifest.pop("round7")
    text = _render(manifest, tmp_path)
    assert "## 1c" not in text


def test_cert_renders_round8_section(tmp_path):
    manifest = dict(MANIFEST)
    manifest["round8"] = {
        "fixes": {"applied": "polarity, swath, ramp, bridging, MC"},
        "live_scans": {
            "kutch_northern_margin": {
                "raw_components": 381, "n_candidates": 8,
                "n_screened": 4, "n_verified": 0,
                "score_model": "L_ONLY_TWO_SIDED_s_live (round-8)"},
        },
        "fusion_034": {
            "raw": 278, "n_screened": 8, "n_mc_pass": 8,
        },
    }
    text = _render(manifest, tmp_path)
    assert "## 1d. Round-8 records" in text
    assert "381 raw -> 8 candidates -> 4 gate survivors" in text
    assert "Monte Carlo p = 0.001" in text
    assert "UNVERIFIED" in text


def test_cert_without_round8_omits_section(tmp_path):
    manifest = dict(MANIFEST)
    manifest.pop("round8", None)
    text = _render(manifest, tmp_path)
    assert "## 1d" not in text
