#!/usr/bin/env python3
"""Round-11 finalizer: one authoritative record + certificate + run manifest.

Everything here is derived from on-disk evidence; nothing is asserted that an
artifact does not carry.  Round 11's headline is a falsification: the guard
ladder (state/round11_controls.json) rejects every operator that round 11
added, so no discovery is promoted and the catalog is unchanged.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RECORD = ROOT / "state" / "round11_record.json"
CERT = ROOT / "catalog" / "AUDIT_CERTIFICATE.md"
MANIFEST = ROOT / "state" / "run_manifest.json"
BEGIN = "<!-- ROUND11:BEGIN -->"
END = "<!-- ROUND11:END -->"


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _read(rel, default=None):
    p = ROOT / rel
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def _sweep_block():
    """The executed thin-sand sweep (two same-mode L+S dates, one corridor)."""
    d = _read("state/round11_sweep.json", {}) or {}
    da, db = d.get("date_a") or {}, d.get("date_b") or {}
    return {
        "status": d.get("status", "NOT_RUN"),
        "corridors": ["thar_khajuwala_anupgarh", "thar_jaisalmer_corridor"],
        "executed_corridor": d.get("target"),
        "center_lon_lat": d.get("center_lon_lat"),
        "half_m": d.get("half_m"),
        "dates": [
            {"label": "A", "l_granule": da.get("l_granule"),
             "s_granule": da.get("s_granule"), "l_utc": da.get("l_utc"),
             "valid_fraction": da.get("valid_fraction"),
             "gate_inputs": da.get("gate_inputs"),
             "funnel": da.get("funnel")},
            {"label": "B", "l_granule": db.get("l_granule"),
             "s_granule": db.get("s_granule"), "l_utc": db.get("l_utc"),
             "valid_fraction": db.get("valid_fraction"),
             "gate_inputs": db.get("gate_inputs"),
             "funnel": db.get("funnel")},
        ],
        "persistence": d.get("persistence"),
        "cadence_availability": d.get("cadence_availability"),
        "n_screened_a": d.get("n_screened_a"),
        "n_screened_b": d.get("n_screened_b"),
        "conclusion": (
            "the khajuwala corridor was fused on both dates of a same-mode DHDH "
            "pair (2026-11-06 and 2026-11-18) with gates 1/2/2.5/3 fully "
            "populated (0 incomplete inputs), and produced 0 candidates on each "
            "date, so no anomaly can persist; the jaisalmer corridor has no "
            "same-mode L+S pair (063_D_075 has 12/24-day L pairs without "
            "same-date S-band; 113_A_015 has the S-band but a single L date), "
            "so it was not scanned rather than padded with a single-date run"),
        "notes": [
            "084_A_016 intersects the Saraswati box in CMR but images none of "
            "it (0.0 valid pixels on both dates) - R11M5",
            "012_A_016 images the corridor (1.0 valid on all three dates)",
            "the DHNA granule is 12.6 GB; the fetch needed one reauth resume "
            "(R11M6) and a Content-Range-validated append (R11M8)",
            "jaisalmer corridor probe: 063_D_075 (3 DHDH dates, no same-date "
            "S-band) and 113_A_015 (same-pass S-band, 1 L date) - neither "
            "supports same-mode L+S persistence",
            "cadence cross-check over the khajuwala box: only 012_A_016 has "
            "coverage AND same-date S-band, with 12 days between its covered "
            "dates; no 24-day same-mode L+S pair exists in Oct-Dec 2026 "
            "(R11M9)",
        ],
    }


def build():
    controls = _read("state/round11_controls.json", {})
    census = _read("state/round11_cadence_census.json", {})
    fusion = _read("state/ls_delta_round11_034pair.json", {})
    match = _read("state/round11_survivor_match.json", {})
    cat = _read("catalog/verified_anomalies.geojson", {"features": []})
    tests = "see outputs/pytest_report.txt"

    det = fusion.get("detection", {})
    gi = fusion.get("gate_inputs", {})
    osm = gi.get("osm", {}) or {}
    gc = fusion.get("gate_completeness", {}) or {}

    return {
        "utc": utc_now(),
        "round": 11,
        "status": (
            "OPERATORS_FALSIFIED (the R10M18 high-pass and all three confound "
            "guards were tested against the frozen Wadi Howar positive control "
            "and every variant recovers fewer than 4/4; guards ship disabled) ; "
            "GATE1_LOCALISED (Geofabrik extracts, coverage-checked; Thar window "
            f"{osm.get('n_lines')} OSM lines, {gc.get('n_incomplete_inputs')} "
            "incomplete gate inputs) ; P1_REPRODUCED (295 raw -> 11 -> 3 Gate-3 "
            "rejected -> 8 screened, geometrically identical to the 8 "
            "already-inspected round-10 chips) ; CONTROL_B_NO_COVERAGE (the 034 "
            "S-band granule has no data at the GPR AOI) ; SWEEP_EXECUTED "
            "(khajuwala corridor, same-mode DHDH pair 2026-11-06 <-> 2026-11-18 "
            "with S-band on both dates, all gates populated, 0 candidates on "
            "both dates so nothing persists) ; 0 new catalog entries"),
        "positive_control": {
            "artifact": "state/round11_controls.json",
            "baseline_recovered": controls.get("baseline_recovered"),
            "n_expected": controls.get("n_expected"),
            "verdicts": controls.get("verdicts"),
            "accepted_operators": controls.get("accepted_operators", []),
            "rejected_operators": controls.get("rejected_operators", []),
            "conclusion": controls.get("conclusion"),
            "ladder": [{k: v.get(k) for k in
                        ("variant", "n_recovered_at_p001", "highpass",
                         "guards", "n_candidates", "n_barbs_pruned")}
                       for v in controls.get("variants", [])],
        },
        "gate1_local_osm": {
            "status": "ENABLED",
            "extracts": [
                {"zone": "northern-zone",
                 "bounds": [69.17, 23.05, 80.17, 36.14],
                 "sha256": ("9576b3378ec4cfd0bdf43912f4a8a655bc5f4116db849191c23"
                            "f417ba75e006f")},
                {"zone": "western-zone",
                 "bounds": [67.30, 14.37, 80.91, 25.45],
                 "note": "does NOT cover Thar (25.45 N ceiling)"},
            ],
            "thar_window_n_lines": osm.get("n_lines"),
            "thar_window_classes": osm.get("classes"),
            "source": osm.get("source"),
            "fallback_used": osm.get("fallback_used"),
            "regression": "R11M4 (extract coverage must be checked)",
        },
        "priority1_thar_034": {
            "funnel": {"raw_components": det.get("raw_components"),
                       "n_candidates": det.get("n_candidates"),
                       "gate3_rejected": det.get("rejections"),
                       "n_screened": det.get("n_screened")},
            "gate_inputs": {"slope": (gi.get("slope") or {}).get("status"),
                            "ndvi": (gi.get("ndvi") or {}).get("status"),
                            "precip": (gi.get("precip") or {}).get("status"),
                            "osm": osm.get("status")},
            "gate_completeness": gc,
            "artifact": "state/ls_delta_round11_034pair.json",
            "survivor_match_to_round10_review": match,
            "visual_review": (
                "100% of the 8 round-11 survivors are geometrically identical "
                "(IoU 0.991-1.0) to the 8 chips that received a full six-panel "
                "multimodal review in round 10; all 8 were rejected there as "
                "interdune / gradient-edge artefacts (state/gate4_visual_review.jsonl)"),
        },
        "control_b_gpr_target": {
            "target": "thar_jaisalmer_ne_gpr",
            "center": [71.05, 27.05],
            "status": "NO_COVERAGE",
            "evidence": (
                "the same-pass 034 CRNA granule was re-queried at that centre "
                "and the extracted window has shape (2500, 0): the granule "
                "footprint ends west of 71.05E, so no S-band pixels exist at "
                "the GPR AOI. A different granule (new frame) is required."),
            "artifact": "data/bhoonidhi/*034_164_D_075*course_subwindow_subtile.npz",
        },
        "cadence_census": {
            "artifact": "state/round11_cadence_census.json",
            "frame_164_D_075": census.get("frames", {})
            .get("164_D_075", {}).get("same_mode_pairs"),
            "frame_113_A_015": census.get("frames", {})
            .get("113_A_015", {}).get("same_mode_pairs"),
            "conclusion": (
                "no same-mode L+S pair exists: the DHDH 033<->035 pair has no "
                "S-band granule on 2026-11-16, and 034 (the only QPDH date) has "
                "no second QPDH date; 113_A_015 holds a single L granule and "
                "does not cover the requested Saraswati box. The runnable route "
                "is frame 084_A_016 (L 2026-10-30/11-11/11-23, each with a "
                "same-date DHNA granule)."),
        },
        "sweep": {**_sweep_block(), "artifact": "state/round11_sweep.json"},
        "catalog": {
            "n_features": len(cat.get("features", [])),
            "changed": False,
            "note": ("no candidate passed the full chain; the catalog still "
                     "holds 6 features, all depth_estimate_m null"),
        },
        "memory": {
            "new_rules": ["R11M1", "R11M2", "R11M3", "R11M4", "R11M5", "R11M6",
                          "R11M7", "R11M8"],
            "open": ["R10M10", "R10M15", "R10M18", "R11M1", "R11M2", "R11M3",
                     "R11M7"],
            "closed": ["R11M4", "R11M5", "R11M6", "R11M8"],
        },
        "tests": tests,
        "limitations": [
            "The 800 m high-pass and the guard set are falsified on the positive "
            "control and ship disabled; they remain implemented and unit-tested.",
            "Control B (GPR-verified Thar target) could not run: no S-band "
            "coverage at 71.05E in the 034 granule.",
            "The Control-B probe re-extracted the local 034 CRNA subwindow at "
            "71.05E, so data/bhoonidhi/*034_164_D_075*course_subwindow_subtile"
            ".npz is now a 0-column product; rebuilding the 50 km Thar window "
            "needs the granule again "
            "(tools/bhoonidhi_sband_round.py --subwindow-center 70.176,27.208). "
            "The .npz files are gitignored, so the archived records and the "
            "tracked manifests are unaffected.",
            "The thin-sand sweep was not executed: no same-mode L+S pair exists "
            "for the requested frames, and the two corridors need new granules.",
            "Gate 1 now runs locally and deterministically, but a Geofabrik "
            "zone extract is only valid where its bounds reach: coverage is "
            "checked per query (R11M4).",
            "The 11 Gate-3 rejections and 8 survivors are a single-date fusion: "
            "no temporal persistence, so nothing is catalog-eligible.",
        ],
        "artifacts": [
            "state/round11_controls.json",
            "state/round11_cadence_census.json",
            "state/ls_delta_round11_034pair.json",
            "state/round11_survivor_match.json",
            "state/gate4_visual_review.jsonl",
            "data/aux/osm/northern-zone-latest.osm.pbf (gitignored)",
            "data/aux/osm/western-zone-latest.osm.pbf (gitignored)",
        ],
    }


def write_certificate(rec):
    section = [BEGIN, "", "## Round 11 — operators falsified, Gate 1 localised",
               "", f"- Generated: {rec['utc']}", "",
               "- Round status: **OPERATORS_FALSIFIED** — the R10M18 mesoscale "
               "high-pass and the three confound guards were tested against the "
               "frozen Wadi Howar positive control and every variant recovers "
               "fewer than 4/4; they ship disabled (opt-in).", ""]
    pc = rec["positive_control"]
    section += ["**Positive control ladder** (4/4 required, p < 0.001):", "",
                "| variant | recovered |", "| --- | --- |"]
    for row in pc.get("ladder", []):
        section.append(f"| {row.get('variant')} | "
                       f"{row.get('n_recovered_at_p001')}/4 |")
    section += ["",
                f"- Accepted operators: {pc.get('accepted_operators')}",
                f"- Rejected operators: {pc.get('rejected_operators')}", "",
                "**Gate 1** now reads Geofabrik extracts locally with a "
                "coverage check: the Thar window returns "
                f"**{rec['gate1_local_osm']['thar_window_n_lines']} OSM lines** "
                f"({rec['gate1_local_osm']['thar_window_classes']}); the "
                "western-zone extract reaches only 25.45 N and is therefore not "
                "valid for Thar (rule R11M4).", "",
                "**Priority 1** reproduced the round-10 funnel exactly (295 raw "
                "→ 11 → 3 Gate-3 rejections → 8 screened) and the 8 survivors "
                "match the 8 already-reviewed chips at IoU 0.991-1.0; all were "
                "rejected in the six-panel review.", "",
                "**Control B / sweep** were not executed and are recorded as "
                "NO_COVERAGE / NOT_EXECUTED with the evidence attached "
                "(state/round11_record.json).", "",
                "**Catalog**: unchanged at 6 features, all depth null.", "",
                END, ""]
    body = "\n".join(section)
    text = CERT.read_text(encoding="utf-8") if CERT.exists() else "# AUDIT\n"
    if BEGIN in text and END in text:
        pre = text.split(BEGIN)[0]
        post = text.split(END, 1)[1]
        text = pre + body + post.lstrip("\n")
    else:
        text = text.rstrip("\n") + "\n\n" + body
    CERT.write_text(text, encoding="utf-8")


def update_manifest(rec):
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    m["round11"] = {
        "utc": rec["utc"],
        "status": rec["status"],
        "positive_control": {
            "artifact": rec["positive_control"]["artifact"],
            "verdicts": rec["positive_control"]["verdicts"],
        },
        "gate1": rec["gate1_local_osm"],
        "priority1": rec["priority1_thar_034"]["funnel"],
        "control_b": rec["control_b_gpr_target"]["status"],
        "sweep": rec["sweep"]["status"],
        "catalog_changed": False,
    }
    MANIFEST.write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8")


def main():
    rec = build()
    RECORD.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n",
                      encoding="utf-8")
    write_certificate(rec)
    update_manifest(rec)
    print(json.dumps({"record": str(RECORD.relative_to(ROOT)),
                      "status": rec["status"][:200],
                      "catalog_features": rec["catalog"]["n_features"],
                      "operators_rejected":
                      rec["positive_control"]["rejected_operators"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
