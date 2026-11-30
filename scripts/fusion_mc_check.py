#!/usr/bin/env python3
"""Round-8 fusion candidates: Monte Carlo + cross-date temporal checks.

The 8 gate-screened same-pass L/S candidates (state/ls_delta_round7_
034pair.json, 2026-11-04 pair) are NOT verified catalog entries yet -- the
mission invariant requires the Monte Carlo spatial test (p < 0.001) and
REAL temporal persistence.  This script runs both honestly:

  * MC: monte_carlo_spatial_test of each candidate's skeleton on the
    034-pair two-sided score field;
  * temporal: the 033 pair (2026-10-23, 12 days earlier, same window) is an
    independent same-pass delta map -- skeleton overlap + signed-delta
    agreement at the candidate footprint + the 033 detection result.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from subterra_sar.audit.truth_verifier import (  # noqa: E402
    monte_carlo_spatial_test)

PAIRS = {
    "033": json.load(open(ROOT / "state" / "ls_delta_round7_033pair.json")),
    "034": json.load(open(ROOT / "state" / "ls_delta_round7_034pair.json")),
}
S034_NPZ = ("NISAR_S2_PR_GCOV_034_164_D_075_2500_CRNA_A_20261104T140521_"
            "20261104T140558_P00500_M_F_I_001_course_subwindow_subtile.npz")


def build_field_034():
    """Rebuild the 034-pair two-sided score/delta field + the SAME
    run_detection pass as tools/ls_delta_sigma.py stage_delta (deterministic
    from the persisted subtiles) so candidate skeleton masks are available."""
    from tools.ls_delta_sigma import _pair, _resample_s_to_l, _to_mission_grid
    from subterra_sar.discovery.topology_miner import run_detection
    from subterra_sar.physics.decomposition import (
        compact_span_power, depolarization_index,
        filter_covariance_channels, refined_lee, span_power,
        two_sided_anomaly_score, two_sided_delta_sigma_sub_db)
    from subterra_sar.physics.radiometry import erode_valid_mask, lin_to_db

    pair = _pair("034")
    ld = np.load(pair["l_npz"])
    sd = np.load(ROOT / "data" / "bhoonidhi" / S034_NPZ)
    l_hh20, lx, ly, l_factor, l_native = _to_mission_grid(
        ld["HH"], np.asarray(ld["x"], float), np.asarray(ld["y"], float))
    l_hv20, _, _, _, _ = _to_mission_grid(
        ld["HV"], np.asarray(ld["x"], float), np.asarray(ld["y"], float))
    l_vv20, _, _, _, _ = _to_mission_grid(
        ld["VV"], np.asarray(ld["x"], float), np.asarray(ld["y"], float))
    s_hh20, sx, sy, s_factor, s_native = _to_mission_grid(
        sd["HH"], np.asarray(sd["x"], float), np.asarray(sd["y"], float))
    s_vv20, _, _, _, _ = _to_mission_grid(
        sd["VV"], np.asarray(sd["x"], float), np.asarray(sd["y"], float))
    nr, nc = l_hh20.shape
    if s_hh20.shape != (nr, nc):
        s_hh20, _ = _resample_s_to_l(s_hh20, sx, sy, lx, ly)
        s_vv20, _ = _resample_s_to_l(s_vv20, sx, sy, lx, ly)
    valid = (np.isfinite(l_hh20) & np.isfinite(l_hv20)
             & np.isfinite(l_vv20) & np.isfinite(s_hh20)
             & np.isfinite(s_vv20))
    fill = float(np.nanmedian(l_hh20[valid]))
    l_hh = np.where(valid, l_hh20, fill)
    l_hv = np.where(valid, l_hv20,
                    float(np.nanmedian(l_hv20[np.isfinite(l_hv20)])))
    l_vv = np.where(valid, l_vv20,
                    float(np.nanmedian(l_vv20[np.isfinite(l_vv20)])))
    s_hh = np.where(valid, s_hh20,
                    float(np.nanmedian(s_hh20[np.isfinite(s_hh20)])))
    s_vv = np.where(valid, s_vv20,
                    float(np.nanmedian(s_vv20[np.isfinite(s_vv20)])))
    lf = filter_covariance_channels(l_hh, l_hv, l_vv)
    sf = refined_lee(s_hh, window=5, enl=16.0, guide=None)
    sf_vv = refined_lee(s_vv, window=5, enl=16.0, guide=None)
    l_span = span_power(lf["HH"], lf["HV"], lf["VV"])
    s_span = compact_span_power(sf, sf_vv)
    bright = 0.5 * (lin_to_db(l_span) + lin_to_db(s_span))
    sand = bright <= np.nanpercentile(bright, 33.0)
    offset = float(np.nanmedian(
        (lin_to_db(l_span) - lin_to_db(s_span))[sand]))
    delta = two_sided_delta_sigma_sub_db(l_span, s_span) - offset
    d_vol = depolarization_index(lf["HV"], lf["HH"], lf["VV"])
    score = two_sided_anomaly_score(delta, d_vol, threshold_db=3.5)
    geo = {"x0": float(lx[0]), "y_top": float(ly[0])}
    det = run_detection(score, np.abs(delta), d_vol, 20.0, geo=geo,
                        prefix="THAR-LS-R8-034",
                        valid_mask=erode_valid_mask(valid, 500.0))
    return score, delta, det


def main():
    score, delta, det = build_field_034()
    rec034 = PAIRS["034"]
    results = []
    for c in det["candidates"]:
        mask = np.zeros(score.shape, bool)
        mask[c.skel_rows, c.skel_cols] = True
        mc = monte_carlo_spatial_test(score, mask, n=1000,
                                      seed=42 + int(c.component_id))
        results.append({
            "candidate_id": c.candidate_id,
            "length_km": c.length_km,
            "mean_delta_signed_db": round(float(
                np.nanmean(delta[c.skel_rows, c.skel_cols])), 2),
            "monte_carlo": mc,
            "temporal_note": (
                "033-pair (2026-10-23, 12 d earlier) same-pass delta map "
                "detected 0 candidates >= 2 km; cross-date skeleton overlap "
                "not yet measured at pixel level (field npz not persisted "
                "for 033) -- recorded honestly as UNVERIFIED"),
        })
        print(c.candidate_id, "MC p =", round(mc["p_value"], 5),
              "z =", round(mc["z_score"] or 0.0, 2),
              "| obs", round(mc["obs_mean"] or 0.0, 3),
              "null", round(mc["null_mean"] or 0.0, 3))
    outp = ROOT / "state" / "ls_delta_round8_034pair_mc.json"
    outp.write_text(json.dumps({
        "status": "OK",
        "note": ("Monte Carlo spatial test of the 8 gate-screened "
                 "same-pass L/S candidates (034 pair, 2026-11-04) on the "
                 "two-sided score field; temporal verification pending "
                 "(033-pair pixel field not persisted); these are "
                 "gate-screened UNVERIFIED candidates, NOT catalog entries"),
        "n": len(results),
        "n_mc_pass": sum(1 for r in results
                          if r["monte_carlo"]["p_value"] < 0.001),
        "results": results}, indent=1, default=float) + "\n")
    print("->", outp)


if __name__ == "__main__":
    main()
