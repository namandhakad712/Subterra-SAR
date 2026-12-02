"""Round-10 test -- audit certificate renders the round-10 section."""
import json
from pathlib import Path

from subterra_sar.audit.truth_verifier import build_audit_certificate

MANIFEST = json.loads(
    (Path(__file__).resolve().parents[1] / "state" / "run_manifest.json")
    .read_text(encoding="utf-8"))


def test_cert_renders_round10_section(tmp_path):
    manifest = dict(MANIFEST)
    manifest["round10"] = {
        "status": "PRIORITY1_EXECUTED__PRIORITY2_PARTIAL",
        "env": {"platform": "Windows 11 / Python 3.14.7",
                "tests": "172 collected"},
        "memory_store": {"tiers": ["1_episodic_runs.sqlite",
                                   "2_semantic_knowledge.json",
                                   "3_failure_registry.yaml",
                                   "4_evolution_generation.json"],
                         "positive_control_gate": "PASS_WADI_HOWAR"},
        "research": {"n_verified": 1, "n_total": 4,
                     "artifact": "docs/verified_claims.jsonl"},
        "priority1_same_pass_ls": {
            "pair": "L2 034_164_D_075 QPDH + S2 034_164_D_075 CRNA",
            "window": [70.176, 27.208],
            "band_pass": {"delta_abs_max_db": 9.5, "l_hh_max_db": -8.0,
                          "rejected_fraction_of_eroded_valid": 0.0794},
            "funnel": {"raw_components": 286, "n_candidates": 11,
                       "n_screened": 8, "n_gate_rejected": 3,
                       "gate_rejection_codes": ["SURFACE_VEGETATION_OR_MOISTURE"],
                       "n_mc_significant": 8},
            "catalog_status": "NOT_CATALOGED (single-date fusion)",
            "candidates": [{"candidate_id": "THAR-LS-R8-034-C1119",
                            "length_km": 4.07, "sinuosity": 1.2009,
                            "mean_delta_db": 7.67, "polarity": "RR-2",
                            "depth_m": 1.41,
                            "depth_iqr_m": [1.3, 1.5], "p_value": 0.000999}],
        },
        "priority2_sband_depth": {
            "kutch_northern_margin": {
                "census": {"all": 35, "online": 34},
                "conclusion": "same-date S-band available",
                "depths": [{"candidate_id": "kutch_northern_margin-LIVE-C049",
                            "depth_m": 1.2, "depth_iqr_m": [1.0, 1.4],
                            "in_band_fraction": 0.8,
                            "median_abs_delta_db": 6.5}]},
            "sahara_selima_wadihowar": {
                "census": {"all": 0, "online": 0},
                "conclusion": "no S-band coverage -> depth UNAVAILABLE"},
        },
        "gate4_visual_review": {"reviewer_model": "vision-agent-test",
                                "n_reviewed": 11,
                                "verdicts": {"reject": 9, "accept": 2},
                                "note": "deterministic surrogate retained "
                                        "as fallback"},
        "limitations": ["depth is idealized dry-sand two-way attenuation"],
    }
    out = tmp_path / "AUDIT_CERTIFICATE.md"
    build_audit_certificate(manifest, str(out))
    text = out.read_text(encoding="utf-8")
    assert "## 1f. Round-10 records" in text
    assert "Round-9 band-pass ACTIVE" in text
    assert "286 raw -> 11 candidates -> 8 screened -> 8 MC-significant" in text
    assert "Gates 1-3 rejected 3 candidate(s)" in text
    assert "kutch_northern_margin: census all=35 online=34" in text
    assert "no S-band coverage" in text
    assert "vision-agent-test" in text
    assert "depth is idealized dry-sand" in text


def test_round10_absent_means_no_section(tmp_path):
    manifest = {k: v for k, v in MANIFEST.items() if k != "round10"}
    out = tmp_path / "cert.md"
    build_audit_certificate(manifest, str(out))
    assert "## 1f. Round-10" not in out.read_text(encoding="utf-8")
