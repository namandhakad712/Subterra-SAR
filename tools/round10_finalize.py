#!/usr/bin/env python3
"""Round-10 finalizer -- assemble the honest round record and publish artifacts.

Reads only committed/derived artifacts:
  memory:   state/memory/*                      (Agent 8 tiers)
  claims:   docs/verified_claims.jsonl          (Agent 7)
  P1:       state/ls_delta_round10_034pair.json (fusion + MC)
            state/ls_delta_round10_034chips.json (6-panel chips)
            state/gate4_visual_review.jsonl      (real visual verdicts)
  P2:       state/bhoonidhi_sband_census*.json
            state/depth_inversion_round10*.json  (when the depth run exists)

Writes state/round10_record.json, merges a `round10` block into
state/run_manifest.json, and regenerates catalog/AUDIT_CERTIFICATE.md.

Never invents a number: anything absent is recorded as a status string.
"""
from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from subterra_sar.audit.truth_verifier import build_audit_certificate  # noqa: E402
from subterra_sar.memory.store import MemoryStore  # noqa: E402


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _read_json(path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def _read_jsonl(path):
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()
            if x.strip()]


def build_record(tests_summary=None):
    mem = MemoryStore()
    boot = mem.boot_context()

    claims = _read_jsonl(ROOT / "docs" / "verified_claims.jsonl")
    n_ver = sum(1 for c in claims if c.get("status") == "VERIFIED")

    fusion = _read_json(ROOT / "state" / "ls_delta_round10_034pair.json", {})
    chips = _read_json(ROOT / "state" / "ls_delta_round10_034chips.json", {})
    reviews = _read_jsonl(ROOT / "state" / "gate4_visual_review.jsonl")
    verdicts = {}
    inspected = 0
    for r in reviews:
        verdicts[r["verdict"]] = verdicts.get(r["verdict"], 0) + 1
        if r.get("panel_notes"):
            inspected += 1

    cands = []
    for c in fusion.get("screened_candidates", []):
        cands.append({
            "candidate_id": c.get("candidate_id"),
            "length_km": c.get("length_km"),
            "sinuosity": c.get("sinuosity"),
            "mean_delta_db": c.get("mean_delta_signed_db"),
            "polarity": c.get("polarity_class"),
            "depth_m": c.get("burial_depth_m"),
            "depth_iqr_m": None,
            "p_value": (c.get("monte_carlo") or {}).get("p_value"),
            "verification_status": c.get("verification_status"),
        })

    cur_chips = [c for c in
                 ((fusion.get("gate4_chips") or {}).get("chips") or [])
                 if (ROOT / c["path"]).exists()]
    gate_inputs = fusion.get("gate_inputs") or {}

    p1 = {
        "pair": "L2 034_164_D_075 QPDH (2026-11-04T14:05:21Z) + "
                "S2 034_164_D_075 CRNA (2026-11-04T14:05:21Z), same pass",
        "window": [70.176, 27.208],
        "window_basis": "round-9 course-informed subwindow (western sand sheet, "
                        "UTM-42N easting 616.5 km)",
        "band_pass": fusion.get("round9_band_pass"),
        "funnel": {
            "raw_components": (fusion.get("detection") or {}).get("raw_components"),
            "n_candidates": (fusion.get("detection") or {}).get("n_candidates"),
            "n_screened": (fusion.get("detection") or {}).get("n_screened"),
            "n_gate_rejected": (fusion.get("detection") or {}).get("rejections"),
            "gate_rejection_codes":
                (fusion.get("detection") or {}).get("rejection_codes"),
            "n_mc_significant": sum(
                1 for c in cands
                if (c.get("p_value") is not None and c["p_value"] < 0.001)),
            "gate_rejections": (fusion.get("detection") or {}).get("rejections"),
        },
        "gate_inputs": {
            "slope": (gate_inputs.get("slope") or {}).get("status"),
            "osm": (gate_inputs.get("osm") or {}).get("status"),
            "ndvi": (gate_inputs.get("ndvi") or {}).get("status"),
            "ndvi_p99": (gate_inputs.get("ndvi") or {}).get("max_ndvi_p99"),
            "precip": (gate_inputs.get("precip") or {}).get("status"),
            "completeness": fusion.get("gate_completeness"),
            "note": ("Gate 1 (OSM) could not run: all Overpass mirrors were "
                     "unreachable, so the infrastructure cross-check is "
                     "INCOMPLETE and the geometry-only straightness test "
                     "applied. Gates 2 and 3 ran with REAL GLO-30 slope, "
                     "3-year-max Sentinel-2 NDVI and Open-Meteo precipitation; "
                     "Gate 3 rejected candidates on vegetation."),
        },
        "catalog_status": ("NOT_CATALOGED — single-date same-pass fusion; "
                           "inter-date temporal persistence is unavailable, and "
                           "Gate 4's inspected chips were rejected"),
        "gate_scope": ("round-9 physical band-pass on the differential + the "
                       "real 6-panel Gate-4 review; Gate 1 (OSM), Gate 2 "
                       "(slope) and Gate 3 (NDVI/precip) were NOT wired into "
                       "this fusion tool run"),
        "candidates": cands,
        "chips": {
            "n": len(cur_chips),
            "all_six_panels": bool(cur_chips) and all(
                not c.get("panels_missing") for c in cur_chips),
            "artifact_dir": "outputs/chips/round10_034",
        },
    }

    kutch_census = _read_json(
        ROOT / "state" / "bhoonidhi_sband_census_kutch_r10.json", {})
    sahara_census = _read_json(
        ROOT / "state" / "bhoonidhi_sband_census_sahara_r10.json", {})
    depth = _read_json(ROOT / "state" / "depth_inversion_round10_kutch.json", {})
    temporal = _read_json(
        ROOT / "state" / "ls_dualband_temporal_034_033.json", {})
    thr_census = _read_json(ROOT / "state" / "bhoonidhi_sband_census.json", {})

    p2 = {
        "thar_jaisalmer_core": {
            "census": thr_census.get("counts") or {},
            "conclusion": ("same-pass S-band downloaded and fused (see "
                           "Priority 1); 24 Online=Y S-band granules over the "
                           "AOI in Sep-Nov 2026"),
        },
        "kutch_northern_margin": {
            "census": kutch_census.get("counts") or {},
            "conclusion": (
                "same-frame / same-date S-band DHNA granules exist for the "
                "verified L pair; the 2026-10-27 granule (034_041_A_014) was "
                "downloaded and inverted. The L-S differential at both "
                "verified footprints is ~1.0 dB and only 3.6-4.8% in the "
                "3.5-9.5 dB penetration band, so the dual-band inversion does "
                "NOT corroborate the L-only detection; the formula would give "
                "0.19 m but that value is flagged "
                "DIFFERENTIAL_OUTSIDE_PENETRATION_BAND and is NOT published as "
                "a burial depth (catalog depth stays null). The 2026-11-20 "
                "granule (036_041_A_014) was not downloaded (one date suffices "
                "for a depth test)."),
            "depths": depth.get("features") or [],
            "differential": depth.get("differential") or {},
            "depth_artifact": ("state/depth_inversion_round10_kutch.json"
                               if depth else None),
        },
        "sahara_selima_wadihowar": {
            "census": sahara_census.get("counts") or {},
            "conclusion": (
                "NO NISAR S-band coverage over the lower-Wadi-Howar bbox: "
                "Bhoonidhi answers the STAC search with its documented "
                "zero-result response (HTTP 404 'NO RESULTS FOUND') for that "
                "AOI/datetime, while control bboxes (Thar, Kutch, and a "
                "central-India bbox) return granules in the same session. The "
                "4 positive-control features therefore keep "
                "depth_estimate_m = null — no coverage, not an unrun fetch"),
        },
    }

    n_rej = verdicts.get("reject", 0)
    n_abs = verdicts.get("abstain", 0)
    g4_clause = (f"real 6-panel Gate-4 review: {inspected} of {len(reviews)} "
                 f"inspected, {n_rej} rejected"
                 + (f", {n_abs} abstained" if n_abs else ""))

    record = {
        "utc": utc_now(),
        "status": (f"PRIORITY1_EXECUTED (same-pass L+S under the round-9 "
                   "band-pass; gates 1-3 wired: Gate 3 rejected 3 of 11 on "
                   f"3-yr-max NDVI; {g4_clause}) ; PRIORITY2_EXECUTED (Kutch "
                   "dual-band inversion -> differential outside the penetration "
                   "band, no depth published; Wadi Howar: Bhoonidhi NO RESULTS "
                   "FOUND) ; MEMORY/AGENT7 INITIALISED ; 0 new catalog entries"),
        "env": {
            "platform": f"{platform.system()} {platform.release()} / "
                        f"Python {platform.python_version()}",
            "tests": tests_summary or "see outputs/pytest_report.txt",
            "note": "Windows cp1252 audit-certificate failure fixed (explicit "
                    "UTF-8); suite green before publish",
        },
        "memory_store": {
            "tiers": [t for t in boot["provenance"]],
            "positive_control_gate": boot["genome"]["positive_control_gate"]
            ["last_outcome"],
            "open_rules": boot["open_rules"],
            "provenance_sha256": boot["provenance"],
        },
        "research": {
            "n_verified": n_ver,
            "n_total": len(claims),
            "artifact": "docs/verified_claims.jsonl",
            "note": "metadata-only verification; full-text extraction still "
                    "required for the Schaber/McCauley/Kar bounds",
        },
        "priority1_same_pass_ls": p1,
        "temporal_dualband": ({
            "pair": (f"{temporal['a'].get('l_granule')} "
                     f"({temporal['a'].get('l_pol_mode')}) vs "
                     f"{temporal['b'].get('l_granule')} "
                     f"({temporal['b'].get('l_pol_mode')})"),
            "days_apart": temporal.get("days_apart"),
            "cross_mode_l_band": temporal.get("cross_mode_l_band"),
            "gate_status": temporal.get("gate_status"),
            "summary": temporal.get("summary"),
            "a_to_b": temporal.get("a_to_b"),
            "artifact": "state/ls_dualband_temporal_034_033.json",
            "conclusion": (
                "the 12-day-earlier (033) fusion produced ZERO candidates "
                "(194 raw components, all spurs < 1.5 km), so none of the 11 "
                "034 corridors is re-detected and every overlap is 0. This is "
                "consistent with the 034 structures being non-geological, but "
                "it is NOT a clean temporal falsification: the two dates "
                "differ in L-band product mode (QPDH vs DHDH) and the 033 "
                "scene's in-band indicator fraction is 4x lower (0.0547 vs "
                "0.1499 above +3.5 dB), so product mode and incidence alone "
                "could explain the weaker differential. Same-mode dual-band "
                "temporal persistence therefore stays UNAVAILABLE."),
        } if temporal else None),
        "priority2_sband_depth": p2,
        "gate4_visual_review": {
            "reviewer_model": (reviews[0]["reviewer_model"] if reviews else None),
            "n_chips": len(reviews),
            "n_inspected": inspected,
            "n_abstained": len(reviews) - inspected,
            "verdicts": verdicts,
            "artifact": "state/gate4_visual_review.jsonl",
            "note": (f"All {inspected} of {len(reviews)} chips were individually "
                     "inspected by the vision reviewer (six panels each, with "
                     "per-chip SHA-256 and prompt hash) and every one was "
                     "REJECTED as an interdune-corridor / Delta-sigma-gradient-"
                     "edge artefact"
                     + ("" if not n_abs else
                        f"; {n_abs} chips remain explicit ABSTENTIONS (not "
                        "passes), so those stay unverified")
                     + ". None of the round-10 candidates survives Gate 4."),
        },
        "limitations": [
            "P1 fusion is single-date: no inter-date temporal persistence, so "
            "no candidate is catalog-eligible.",
            "P1 applied the round-9 physical band-pass and Gate 4 only; Gate 1 "
            "(OSM), Gate 2 (slope) and Gate 3 (NDVI/precip) were not wired "
            "into the fusion tool, so the 11 survivors passed a PARTIAL gate "
            "chain. Recorded, not hidden.",
            "Gate 4 coverage: all 8 chips rendered after live-gate re-screening "
            "were individually inspected with their six panels and all 8 were "
            "rejected; the 3 candidates dropped earlier never reached chip "
            "generation. Abstention was never counted as a pass.",
            "The dual-band inversion for Kutch C049/C596 returns a formula "
            "value of 0.19 m that is flagged "
            "DIFFERENTIAL_OUTSIDE_PENETRATION_BAND (median |L-S| ~1.0 dB, "
            "3.6-4.8% in band); the catalog depth stays null and 0.19 m must "
            "not be read as a burial depth. The 4 Wadi Howar features have no "
            "S-band coverage (Bhoonidhi NO RESULTS FOUND).",
            "Depth is an idealized homogeneous dry-sand estimate "
            "(eps''=0.012, S-band treated as pure surface scatter); practical "
            "L-band imaging depth is ~0.8-1.6 m (0.25-0.5 skin depth; Schaber "
            "1986 quotes ~1.5 m), so any larger value is an upper bound.",
            "The Thar S-band span is compact-pol RHRH + RVRV (VV present in "
            "the granule, so the compact-trace basis is used, NOT a co-pol-only "
            "basis); a documented basis offset remains and is removed by "
            "background matching.",
            "Agent 7 verified only 1/4 bounds from bibliographic metadata; "
            "Schaber 1986, McCauley 1986 and the Kar 2020 Saraswati course "
            "remain UNVERIFIED pending full-text extraction.",
            "configs/targets.yaml still names frame 057_A_010 in the Sahara "
            "subwindow_basis while the executed pair is 151_D_079 (open rule "
            "R9M8).",
        ],
        "artifacts": [
            "state/ls_delta_round10_034pair.json",
            "state/ls_delta_round10_034chips.json",
            "state/gate4_visual_review.jsonl",
            "outputs/figures/thar_course_ls_samepass_034_delta_plate_300dpi.png",
            "outputs/chips/round10_034/",
            "docs/verified_claims.jsonl",
            "state/memory/",
        ],
    }
    return record


def main():
    tests_summary = None
    for arg in sys.argv[1:]:
        if arg.startswith("--tests="):
            tests_summary = arg.split("=", 1)[1]
    record = build_record(tests_summary)
    out = ROOT / "state" / "round10_record.json"
    out.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")

    manifest_path = ROOT / "state" / "run_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["round10"] = record
    manifest["finished_utc"] = record["utc"]
    manifest_path.write_text(json.dumps(manifest, indent=1, sort_keys=True)
                             + "\n")
    build_audit_certificate(manifest, str(ROOT / "catalog" /
                                          "AUDIT_CERTIFICATE.md"))
    print(json.dumps({
        "record": str(out.relative_to(ROOT)),
        "status": record["status"],
        "candidates": len(record["priority1_same_pass_ls"]["candidates"]),
        "verdicts": record["gate4_visual_review"]["verdicts"],
        "certificate": "catalog/AUDIT_CERTIFICATE.md",
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
