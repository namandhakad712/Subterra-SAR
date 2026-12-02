#!/usr/bin/env python3
"""Round-10b -- dual-band cross-date spatial reproduction test.

Compares two same-pass L+S fusion dates (034 = 2026-11-04 QPDH+CRNA,
033 = 2026-10-23 DHDH+CRNA) and measures how much of each candidate's corridor
is re-detected on the other date, at 100 m and 250 m tolerance.

RIGOUR NOTE (must be read with the numbers): the two dates are NOT the same
L-band product mode (QPDH vs DHDH), so this is a CROSS-MODE SPATIAL check and
it does NOT satisfy the round-9 same-mode temporal-persistence gate. A high
overlap shows the differential structure is spatially reproducible; it does
NOT confirm a buried channel and it does not make anything catalog-eligible.
Same-mode dual-band temporal persistence remains UNAVAILABLE until a second
QPDH (or a second DHDH) same-pass L+S acquisition exists.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from subterra_sar.audit.temporal_geometry import compare_candidates  # noqa: E402


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def mode_of(granule):
    g = str(granule or "")
    for token in ("DHDH", "QPDH", "CRNA", "DHNA"):
        if token in g:
            return token
    return None


def _granule(rec):
    """Granule id from either record shape (flat or nested under l_band)."""
    for key in ("l_granule", "granule_id"):
        if rec.get(key):
            return rec[key]
    return ((rec.get("l_band") or {}).get("granule_id"))


def _s_granule(rec):
    for key in ("s_granule",):
        if rec.get(key):
            return rec[key]
    return ((rec.get("s_band") or {}).get("granule_id"))


def _acq(rec):
    for key in ("l_utc", "acquisition_utc_primary"):
        if rec.get(key):
            return rec[key]
    return ((rec.get("l_band") or {}).get("acquisition_utc"))


def gate_status(mode_a, mode_b):
    """SAME_MODE / CROSS_MODE / UNKNOWN -- never silently 'same'."""
    if not mode_a or not mode_b:
        return ("UNKNOWN_L_MODE -- treat as exploratory: a missing product-mode "
                "token can not establish same-mode pairing"), False
    if mode_a == mode_b:
        return ("SAME_MODE -- may be read together with the other round-9 "
                "temporal evidence"), False
    return ("CROSS_MODE_EXPLORATORY -- does NOT satisfy the round-9 same-mode "
            "temporal gate; nothing is promoted"), True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True, help="newer-date fusion/geometry JSON")
    ap.add_argument("--b", required=True, help="older-date fusion/geometry JSON")
    ap.add_argument("--out", default=str(ROOT / "state" /
                                         "ls_dualband_temporal_034_033.json"))
    ap.add_argument("--tol", default="100,250")
    args = ap.parse_args()

    a = json.loads(Path(args.a).read_text(encoding="utf-8"))
    b = json.loads(Path(args.b).read_text(encoding="utf-8"))
    a_c = a.get("candidates") or a.get("screened_candidates") or []
    b_c = b.get("candidates") or b.get("screened_candidates") or []
    tols = tuple(float(x) for x in args.tol.split(",") if x.strip())

    l_mode_a, l_mode_b = mode_of(_granule(a)), mode_of(_granule(b))
    gate, cross_mode = gate_status(l_mode_a, l_mode_b)

    res = compare_candidates(a_c, b_c, epsg=int(a.get("epsg") or 32642),
                             tols=tols)
    out = {
        "utc": utc_now(),
        "mode": "dual-band cross-date SPATIAL reproduction",
        "a": {"record": Path(args.a).name, "l_granule": _granule(a),
              "s_granule": _s_granule(a), "l_utc": _acq(a),
              "l_pol_mode": l_mode_a, "n_candidates": len(a_c),
              "sha256": sha256(args.a)},
        "b": {"record": Path(args.b).name, "l_granule": _granule(b),
              "s_granule": _s_granule(b), "l_utc": _acq(b),
              "l_pol_mode": l_mode_b, "n_candidates": len(b_c),
              "sha256": sha256(args.b)},
        "days_apart": None,
        "cross_mode_l_band": bool(cross_mode),
        "gate_status": gate,
        **res,
    }
    # days apart from the acquisition stamps when both parse
    try:
        from datetime import datetime as _dt
        da = _dt.fromisoformat(str(_acq(a)).replace("Z", "+00:00"))
        db = _dt.fromisoformat(str(_acq(b)).replace("Z", "+00:00"))
        out["days_apart"] = abs((da - db).days)
    except Exception:  # noqa: BLE001
        pass

    p = Path(args.out)
    if not p.is_absolute():
        p = ROOT / p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    Path(str(p) + ".manifest.json").write_text(json.dumps({
        "artifact": p.name, "sha256": sha256(p), "utc": utc_now(),
        "cross_mode_l_band": cross_mode,
        "tolerances_m": list(tols),
        "synthetic": False,
    }, indent=1, sort_keys=True) + "\n")

    print(json.dumps({
        "out": str(p.relative_to(ROOT)),
        "cross_mode_l_band": cross_mode,
        "days_apart": out["days_apart"],
        "summary": out["summary"],
        "a_to_b": [{k: r[k] for k in ("candidate_id", "overlap", "verdict")}
                   for r in out["a_to_b"]],
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
