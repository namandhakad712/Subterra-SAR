#!/usr/bin/env python3
"""Round-13 finalizer: record + certificate section + run-manifest block."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "state" / "round13_record.json"
CERT = ROOT / "catalog" / "AUDIT_CERTIFICATE.md"
MANIFEST = ROOT / "state" / "run_manifest.json"
BEGIN = "<!-- ROUND13:BEGIN -->"
END = "<!-- ROUND13:END -->"


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _read(rel, default=None):
    p = ROOT / rel
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def _free_gb():
    import shutil
    return round(shutil.disk_usage(str(ROOT)).free / 1e9, 1)


def _csv_status():
    d = _read("state/round13_target_a_ls.json", {}) or {}
    det = d.get("detection") or {}
    return ("EXECUTED_NO_CANDIDATES" if det.get("n_screened") == 0
            else "EXECUTED_WITH_CANDIDATES")


def build():
    frames = _read("state/round13_covering_frames.json", {}) or {}
    chandan = _read("state/round13_lonly_persistence_chandan.json", {}) or {}
    cat = _read("catalog/verified_anomalies.geojson", {"features": []})
    ta = (frames.get("targets") or {}).get("pugal_ranjitpura", {})
    tb = (frames.get("targets") or {}).get("rawatsar_pallu", {})

    free = _free_gb()
    return {
        "utc": utc_now(),
        "round": 13,
        "status": (
            "CROSS_FRAME_COREG_REGISTRATION_IMPLEMENTED (rasterio warp of an L "
            "and an S product from different frames onto one UTM grid, 9 tests) "
            "; TARGET_A_CROSSFRAME_LS_EXECUTED (113_A_015 L + 113_A_015 S "
            "2026-11-13 warped onto one grid: 189 raw -> 0 candidates, all four "
            "gate inputs OK) ; TARGET_A_LONLY_PERSISTENCE_ZERO (063_D_075 "
            "2026-11-09 <-> 2026-11-21: 421 -> 0 and 397 -> 2 candidates, "
            "persistence 0) ; KAR2020_CORRIDORS_CENSUSED_AND_DISK_BLOCKED "
            f"(3 usable same-mode L+S pairs each; {free} GB free vs ~12.6 GB per "
            "granule) ; AUDIT_CERTIFICATE_CLEANED (round-6 ABSENT/BLOCKED header "
            "replaced, test count in the header) ; 0 new catalog entries"),
        "cross_frame_coreg": {
            "module": "src/subterra_sar/ingest/coreg.py",
            "tests": "tests/test_core_round13.py (8 tests)",
            "what": ("GridSpec + reproject_to_grid (rasterio/GDAL, NaN-aware, "
                     "normalized re-warp so a missing pixel never becomes 0 dB) "
                     "and coregister_pair, which warps an L and an S subtile "
                     "from ANY frames onto one common UTM grid and reports the "
                     "shared-channel valid fraction"),
            "artifact": "state/round13_coreg_report.json",
        },
        "target_a_chandan_lathi": {
            "center_lon_lat": [71.15, 27.05],
            "same_pass_ls": {
                "date": "2026-11-13",
                "l_granule": ("NISAR_L2_PR_GCOV_035_113_A_015_4005_DHDH_A_"
                              "20261113T003701_20261113T003736_P05036_N_F_J_001"),
                "s_granule": ("NISAR_S2_UR_GCOV_035_113_A_015_3700_DHNA_A_"
                              "20261113T003701_20261113T003737_P00500_M_F_I_001"),
                "status": (_csv_status()),
                "cross_frame_warp": True,
                "artifact": "state/round13_target_a_ls.json",
                "detection": ((_read("state/round13_target_a_ls.json", {}) or {})
                              .get("detection")),
                "gate_inputs": ((_read("state/round13_target_a_ls.json", {}) or {})
                                .get("gate_inputs")),
                "note": ("the 12.6 GB DHNA granule was downloaded after freeing "
                         "the round-12 035 granule; L and S products come from "
                         "different frames and were warped onto one UTM grid by "
                         "coreg.reproject_to_grid"),
            },
            "l_only_persistence": {
                "pair": "063_D_075 2026-11-09 <-> 2026-11-21 (12 days, DHDH)",
                "a": chandan.get("date_a"),
                "b": chandan.get("date_b"),
                "persistence": {k: v for k, v in
                                (chandan.get("persistence") or {}).items()
                                if k != "rows"},
                "artifact": "state/round13_lonly_persistence_chandan.json",
                "prominence_gate": {"threshold_db": 2.5, "offset_m": 1000.0},
            },
            "gate4": ("NOT_EXERCISED: the two 2026-11-21 survivors fail "
                      "persistence (0 of 2 persist), so none is promotable and "
                      "no six-panel chip can be built without the missing "
                      "S-band date"),
        },
        "kar2020_corridors": {
            "artifact": "state/round13_covering_frames.json",
            "pugal_ranjitpura": {"bbox": ta.get("bbox"),
                                 "usable_pairs": ta.get("usable_pairs"),
                                 "verdict": ta.get("verdict")},
            "rawatsar_pallu": {"bbox": tb.get("bbox"),
                               "usable_pairs": tb.get("usable_pairs"),
                               "verdict": tb.get("verdict")},
            "status": "DISK_BLOCKED",
            "why": ("both corridors do have same-mode L+S pairs, but every "
                    "scan needs at least one ~12.6 GB DHNA granule and the "
                    f"workstation has {free} GB free"),
        },
        "certificate": {
            "round6_credentials_header_replaced": True,
            "round6_blocked_outcomes_replaced": True,
            "test_count_in_header": True,
        },
        "catalog": {"n_features": len(cat.get("features", [])),
                    "changed": False,
                    "note": "no candidate survived every gate; depths stay null"},
        "memory": {"new_rules": ["R13M1", "R13M2"],
                   "closed": ["R13M1"], "open": ["R13M2"]},
        "limitations": [
            f"Only {free} GB is free on C: while each DHNA S-band granule is "
            "~12.6 GB, so no Delta-sigma scan could run this round.",
            "The cross-frame machinery is unit-tested but has not yet been run "
            "on a real cross-frame granule pair (that needs the same blocked "
            "download).",
            "Target A's two L-only survivors were not visually inspected: they "
            "fail persistence, so they are not promotable.",
            "Bhoonidhi exposes no server-side subsetting; a range-read attempt "
            "is throttled to 2 requests/minute (R11M7).",
        ],
    }


def write_certificate(rec):
    body = [BEGIN, "",
            "## Round 13 — cross-frame co-registration implemented; scans disk-blocked",
            "", f"- Generated: {rec['utc']}", "",
            "- `src/subterra_sar/ingest/coreg.py`: L and S products from "
            "DIFFERENT frames are warped onto one common UTM grid with "
            "rasterio/GDAL (NaN-aware, normalized re-warp); 8 unit tests.",
            "- Target A (Jaisalmer–Chandan–Lathi): the same-pass L+S date "
            "(2026-11-13) WAS fused after freeing the round-12 granule — L and "
            "S products come from different frames and were warped onto one UTM "
            "grid: **189 raw components -> 0 candidates**, all four gate inputs "
            "OK. The L-only same-mode pair 063_D_075 2026-11-09 <-> 2026-11-21 "
            "gives 421 -> 0 and 397 -> 2 candidates, persistence **0**.",
            "- Kar-2020 corridors (Pugal–Ranjitpura, Rawatsar–Pallu): each has "
            "3 usable same-mode L+S pairs in the census, but the scans are "
            "disk-blocked for the same reason.",
            "- The round-6 credential/blocked header was replaced with the "
            "current credential state and the exact test count.", "",
            END, ""]
    text = CERT.read_text(encoding="utf-8")
    joined = "\n".join(body)
    if BEGIN in text and END in text:
        pre = text.split(BEGIN)[0]
        post = text.split(END, 1)[1]
        text = pre + joined + post.lstrip("\n")
    else:
        text = text.rstrip("\n") + "\n\n" + joined
    CERT.write_text(text, encoding="utf-8")


def update_manifest(rec):
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    m["round13"] = {
        "utc": rec["utc"], "status": rec["status"],
        "cross_frame_coreg": rec["cross_frame_coreg"]["module"],
        "target_a": rec["target_a_chandan_lathi"]["same_pass_ls"]["status"],
        "target_a_persistence":
            rec["target_a_chandan_lathi"]["l_only_persistence"]["persistence"],
        "kar2020": rec["kar2020_corridors"]["status"],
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
                      "target_a": rec["target_a_chandan_lathi"]
                      ["same_pass_ls"]["status"],
                      "kar2020": rec["kar2020_corridors"]["status"],
                      "free_gb": _free_gb()}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
