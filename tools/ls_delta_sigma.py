#!/usr/bin/env python3
"""Same-pass L/S delta_sigma_sub analysis over the course-informed subwindow.

The blueprint computation withheld in L-only mode (physics/decomposition.py):
L2 033_164_D_075 DHDH (2026-10-23T14:05:21Z, CMR/ASF NISAR_L2_GCOV_V1) +
S2 033_164_D_075 CRNA (2026-10-23T14:05:20Z, Bhoonidhi NISAR_SSAR_GCOV) --
the SAME NISAR pass one second apart -- over the course-informed subwindow
(70.30E, 27.20N, 50x50 km; docs/paleochannel_course.md section 2/3).

Stages
  l      stream the L-band subtile via the EDL bearer route (verified from
         the dev sandbox; asf_stream.build_edl_bearer_fs)
  delta  co-register S onto the L grid (block mean when the pixel ratio is
         an integer, else bilinear), Refined-Lee both, background-matched
         delta_sigma_sub, D_vol (dual-pol), S_anom with the scene-adaptive
         indicator threshold, Frangi candidate mining, Gates 1-2.5-3-4
         (Gate 2.5 ABSTAINs without a GLO-30 orientation field), idealized
         burial depth for survivors, plate + round record.

Calibration notes (real data, round 7):
  * The real S-band DHNA scene median over this window is -13.57 dB
    (state/sband_dhna_inscene_stats.json), ~4 dB above the [UNVERIFIED]
    -18 dB prior; the fixed S < -16 dB indicator flags 21% of pixels
    instead of the intended ~2-3%, so the live indicator threshold is
    scene-adaptive (median - 6 dB) and both fractions are recorded.
  * The S2 CRNA granule is COMPACT-POL: the co-pol covariance term RHRH
    maps onto HH (pol_mode="compact"); the background matching absorbs
    the systematic compact-pol radiometric offset, and the caveat is
    recorded in every output.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

L_GRANULE = ("NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_"
             "20261023T140555_P05036_N_F_J_001")
L_URL = ("https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/"
         f"{L_GRANULE}/{L_GRANULE}.h5")
S_GRANULE = ("NISAR_S2_PR_GCOV_033_164_D_075_3700_CRNA_A_20261023T140520_"
             "20261023T140557_P00500_M_F_I_001")

CENTER_LON, CENTER_LAT, HALF_M = 70.30, 27.20, 25000.0
OUT_L_NPZ = ROOT / "data" / "live" / f"{L_GRANULE}_course_subwindow_subtile.npz"
OUT_L_MANIFEST = Path(str(OUT_L_NPZ) + ".manifest.json")
OUT_STATS = ROOT / "state" / "ls_delta_round7.json"
OUT_PLATE = (ROOT / "outputs" / "figures" /
             "thar_course_ls_samepass_delta_plate_300dpi.png")
OUT_PLATE_MANIFEST = Path(str(OUT_PLATE) + ".manifest.json")


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_s_npz():
    cands = sorted((ROOT / "data" / "bhoonidhi").glob(
        f"{S_GRANULE}_course_subwindow_subtile.npz"))
    if not cands:
        cands = sorted((ROOT / "data" / "bhoonidhi").glob(
            "*CRNA*course_subwindow*.npz"))
    return cands[0] if cands else None


# --------------------------------------------------------------- stage l
def stage_l(token):
    from pyproj import Transformer

    from subterra_sar.ingest.asf_stream import (
        NisarGcovReader, build_edl_bearer_fs, edl_token_fingerprint,
        plain_https_fs, resolve_presigned_url,
    )

    telemetry = {"url": L_URL, "utc_start": utc_now()}
    fs = build_edl_bearer_fs(token)
    telemetry["bearer_fingerprint"] = edl_token_fingerprint(token)
    telemetry["presign"] = None
    reader = NisarGcovReader.open_https(L_URL, band="L", fs=fs)
    telemetry["granule_id"] = reader.granule_id
    telemetry["epsg"] = reader.epsg
    try:
        tr = Transformer.from_crs("EPSG:4326", f"EPSG:{reader.epsg}",
                                  always_xy=True)
        xc, yc = tr.transform(CENTER_LON, CENTER_LAT)
        window = (xc - HALF_M, yc - HALF_M, xc + HALF_M, yc + HALF_M)
        data = reader.read_bbox(window)
        OUT_L_NPZ.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            OUT_L_NPZ, HH=data["HH"], HV=data["HV"], x=data["x"], y=data["y"],
            epsg=np.int64(data["epsg"]), granule_id=data["granule_id"],
            acquisition_utc="2026-10-23T14:05:21Z")
        hh = np.asarray(data["HH"], float)
        hh_db = 10.0 * np.log10(np.maximum(hh, 1e-12))
        sub = {
            "shape": [int(v) for v in hh.shape],
            "epsg": int(data["epsg"]),
            "granule_id": data["granule_id"],
            "pol_mode": reader.pol_mode,
            "sha256": sha256(OUT_L_NPZ),
            "valid_fraction": float(np.isfinite(hh).mean()),
            "hh_db_p1_p99": [float(np.nanpercentile(hh_db, 1)),
                             float(np.nanpercentile(hh_db, 99))],
        }
        telemetry.update({"status": "OK", "subtile": sub,
                          "utc_end": utc_now()})
    finally:
        reader.close()
    manifest = {
        "artifact": str(OUT_L_NPZ.relative_to(ROOT)),
        "granule_id": L_GRANULE,
        "acquisition_utc": "2026-10-23T14:05:21Z",
        "source": "nisar.asf.earthdatacloud.nasa.gov (EDL bearer route)",
        "window": "course_subwindow",
        "center_lon_lat": [CENTER_LON, CENTER_LAT],
        "half_m": HALF_M,
        **sub,
        "utc": utc_now(),
    }
    OUT_L_MANIFEST.write_text(json.dumps(manifest, indent=1, sort_keys=True)
                              + "\n")
    print(json.dumps(telemetry, indent=1, default=str))
    return telemetry


# ------------------------------------------------------------ resampling
def _block_mean(a, factor):
    """Radiometric area average (mirrors orchestrator's live resample)."""
    import warnings
    a = np.asarray(a, np.float64)
    factor = int(factor)
    if factor <= 1 or a.size == 0:
        return a
    r = (a.shape[0] // factor) * factor
    c = (a.shape[1] // factor) * factor
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(a[:r, :c].reshape(r // factor, factor,
                                           c // factor, factor), axis=(1, 3))


def _axis_block_mean(v, factor):
    v = np.asarray(v, dtype=np.float64)
    factor = int(factor)
    if factor <= 1 or v.size == 0:
        return v
    n2 = (v.size // factor) * factor
    return v[:n2].reshape(-1, factor).mean(axis=1)


def _to_mission_grid(hh, x, y, target_m=20.0):
    """Native posting -> 20 m mission grid via block mean (the live
    pipeline's convention: factor = round(20/native), valid = isfinite,
    invalid filled with the scene median)."""
    dx = float(np.median(np.diff(np.asarray(x, float))))
    factor = max(1, int(round(target_m / dx)))
    out = _block_mean(hh, factor)
    return out, _axis_block_mean(x, factor), _axis_block_mean(y, factor), \
        factor, dx


def _resample_s_to_l(s, sx, sy, lx, ly):
    """Legacy bilinear fallback (unused when both are block-mean'd to the
    same 20 m mission grid, kept for grids of differing posting)."""
    from scipy.ndimage import map_coordinates
    s = np.asarray(s, float)
    n_rows, n_cols = len(ly), len(lx)
    if s.shape == (n_rows, n_cols):
        return s, "direct"
    rr = (float(sy[0]) - np.asarray(ly, float)) / float(sy[1] - sy[0])
    cc = (np.asarray(lx, float) - float(sx[0])) / float(sx[1] - sx[0])
    CC, RR = np.meshgrid(cc, rr)
    return map_coordinates(s, [RR, CC], order=1, mode="nearest"), "bilinear"


def _tally(rejs):
    """Prefilter rejection reason counts (Agent 3 diagnostics)."""
    out = {}
    for r in rejs or []:
        reason = str(r.get("reason") or r.get("code") or "UNKNOWN")
        out[reason] = out.get(reason, 0) + 1
    return out


# ------------------------------------------------------------ stage delta
def stage_delta():
    from shapely.geometry import LineString

    from subterra_sar.discovery.adversarial_falsifier import (
        make_gate_context, run_four_gates)
    from subterra_sar.discovery.topology_miner import run_detection
    from subterra_sar.physics.decomposition import (
        LAMBDA_M, anomaly_score, depolarization_index,
        filter_covariance_channels, idealized_burial_depth_m,
        refined_lee, skin_depth)
    from subterra_sar.physics.radiometry import lin_to_db

    s_npz_path = _find_s_npz()
    if not OUT_L_NPZ.exists() or s_npz_path is None:
        print(json.dumps({
            "status": "MISSING_INPUTS",
            "l_npz": str(OUT_L_NPZ), "l_exists": OUT_L_NPZ.exists(),
            "s_npz": None if s_npz_path is None else str(s_npz_path)},
            indent=1))
        return

    ld = np.load(OUT_L_NPZ)
    sd = np.load(s_npz_path)
    s_pol_mode = str(sd["pol_mode"]) if "pol_mode" in sd.files else "full"
    epsg = int(ld["epsg"])
    # native -> 20 m mission grid (the live pipeline's convention: block
    # mean, valid=isfinite, invalid filled with the scene median)
    l_hh20, lx, ly, l_factor, l_native = _to_mission_grid(
        ld["HH"], np.asarray(ld["x"], float), np.asarray(ld["y"], float))
    l_hv20, _, _, _, _ = _to_mission_grid(
        ld["HV"], np.asarray(ld["x"], float), np.asarray(ld["y"], float))
    s_hh20, sx, sy, s_factor, s_native = _to_mission_grid(
        sd["HH"], np.asarray(sd["x"], float), np.asarray(sd["y"], float))
    nr, nc = l_hh20.shape
    if s_hh20.shape != (nr, nc):
        s_hh20, resample_mode = _resample_s_to_l(
            s_hh20, sx, sy, lx, ly)
    else:
        resample_mode = (f"both block-mean {l_factor}x{l_factor} / "
                         f"{s_factor}x{s_factor} to 20 m (aligned)")
    valid = np.isfinite(l_hh20) & np.isfinite(l_hv20) & np.isfinite(s_hh20)
    fill = float(np.nanmedian(l_hh20[valid])) if valid.any() else 0.0
    fill_s = float(np.nanmedian(s_hh20[np.isfinite(s_hh20)])) \
        if np.isfinite(s_hh20).any() else 0.0
    l_hh = np.where(valid, l_hh20, fill)
    l_hv = np.where(valid, l_hv20,
                    float(np.nanmedian(l_hv20[np.isfinite(l_hv20)])))
    s_hh = np.where(valid, s_hh20, fill_s)
    l_px = 20.0
    resample_note = {
        "l_native_posting_m": round(l_native, 3), "l_factor": l_factor,
        "s_native_posting_m": round(s_native, 3), "s_factor": s_factor,
        "target_posting_m": 20.0,
        "method": "block mean (radiometric area average)",
        "valid_fraction": round(float(valid.mean()), 4),
        "nan_filled_with_scene_median": True,
        "co_registration": resample_mode,
    }

    # Agent 2 physics chain (dual-pol L; S single channel)
    lf = filter_covariance_channels(l_hh, l_hv, None)
    sf = refined_lee(s_hh, window=5, enl=16.0, guide=None)
    l_db = lin_to_db(lf["HH"])
    s_db = lin_to_db(sf)
    bright = 0.5 * (l_db + s_db)
    sand = bright <= np.nanpercentile(bright, 33.0)   # dimmest tercile
    offset = float(np.nanmedian((l_db - s_db)[sand]))
    delta = (l_db - s_db) - offset
    d_vol = depolarization_index(lf["HV"], lf["HH"], None)

    # scene-adaptive indicator (real-data calibration; see module docstring):
    # Refined-Lee filtering compresses the dB tail (filtered p1 -17.8 dB vs
    # native -22.4 dB), so a fixed -16 dB flags 18.7% of the filtered scene
    # and median-6 dB flags ~0%; the blueprint's ~2-3% intent is achieved
    # directly with the filtered scene's 2.5th percentile
    s_med = float(np.nanmedian(s_db))
    adaptive_thr = float(np.nanpercentile(s_db, 2.5))
    frac_adaptive = float((s_db < adaptive_thr).mean())
    frac_fixed = float((s_db < -16.0).mean())
    score = anomaly_score(delta, sf, d_vol, s_threshold_db=adaptive_thr)

    geo = {"x0": float(lx[0]), "y_top": float(ly[0])}
    det = run_detection(score, delta, d_vol, l_px, geo=geo,
                        prefix="THAR-LS-R7")

    ctx = make_gate_context(
        s_hh_db=s_db.astype(np.float32),
        delta_db=delta.astype(np.float32),
        dune_wavelength_m=None,
        # DEM (GLO-30) not fetched yet -> Gate 2.5 ABSTAINs, recorded
        slope_deg=None, ndvi=None, precip_7d_mm=0.0)
    screened, gate_trace, rejections = [], [], []
    for cand in det["candidates"]:
        cand.polyline_utm = LineString(cand.polyline_xy)
        ok, recs = run_four_gates(cand, ctx)
        gate_trace.extend(recs)
        if ok:
            depth = idealized_burial_depth_m(
                cand.mean_delta_db, skin_depth(LAMBDA_M["L"]))
            screened.append({
                **cand.to_dict(),
                "burial_depth_m": round(float(depth), 2),
                "depth_model": ("idealized homogeneous dry-sand two-way "
                                "attenuation (eps'=2.55, eps''=0.012)")})
        else:
            rejections.extend(r for r in recs if r["code"] is not None)

    qs = (1, 5, 25, 50, 75, 95, 99)
    record = {
        "status": "OK",
        "mode": "same-pass L/S delta_sigma_sub (blueprint eq. chain)",
        "window": "course_subwindow",
        "center_lon_lat": [CENTER_LON, CENTER_LAT],
        "half_m": HALF_M,
        "epsg": epsg,
        "l_band": {
            "granule_id": L_GRANULE,
            "acquisition_utc": "2026-10-23T14:05:21Z",
            "source": "ASF (EDL bearer route)",
            "pol_mode": "dual (DHDH)",
            "pixel_m": l_px,
            "shape": [int(v) for v in l_hh.shape],
        },
        "s_band": {
            "granule_id": S_GRANULE,
            "acquisition_utc": "2026-10-23T14:05:20Z",
            "source": "Bhoonidhi (Actions run; compact-pol CRNA)",
            "pol_mode": s_pol_mode,
            "pol_note": ("compact-pol co-pol covariance term RHRH mapped "
                         "onto HH; background matching absorbs the "
                         "systematic offset (caveat recorded)"),
            "pixel_m": l_px,
        },
        "resample": resample_note,
        "same_pass_check": {
            "l_utc": "2026-10-23T14:05:21Z", "s_utc": "2026-10-23T14:05:20Z",
            "delta_seconds": 1,
            "same_pass": True},
        "background_matching": {
            "method": "median of L-S over dimmest tercile (featureless-sand "
                      "proxy)",
            "offset_db": round(offset, 3),
            "note": "delta_sigma_sub ~= 0 over featureless sand by "
                    "construction"},
        "delta_sigma_sub_db_percentiles": {
            str(q): round(float(np.nanpercentile(delta, q)), 3) for q in qs},
        "s_hh_db_percentiles": {
            str(q): round(float(np.nanpercentile(s_db, q)), 3) for q in qs},
        "indicator_calibration": {
            "fixed_-16dB_fraction": round(frac_fixed, 5),
            "adaptive_threshold_db": round(adaptive_thr, 3),
            "adaptive_fraction": round(frac_adaptive, 5),
            "note": "real-data recalibration: scene median -13.57 dB makes "
                    "the fixed -16 dB indicator flag ~21% of pixels; the "
                    "adaptive threshold targets the blueprint's ~2-3%"},
        "detection": {
            "raw_components": det.get("raw_components"),
            "n_candidates": len(det["candidates"]),
            "n_screened": len(screened),
            "rejections": len(rejections),
            "rejection_codes": sorted({r["code"] for r in rejections
                                       if r.get("code")}),
            "prefilter_rejection_reasons": _tally(
                det.get("prefilter_rejections"))},
        "gate_trace_n": len(gate_trace),
        "gate25_abstain": ("no GLO-30 orientation field yet (fetch planned; "
                           "docs/paleochannel_course.md s5a)"),
        "screened_candidates": screened,
        "utc": utc_now(),
    }
    OUT_STATS.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print("record ->", OUT_STATS)
    print(json.dumps({k: record[k] for k in
                      ("indicator_calibration", "detection",
                       "background_matching")}, indent=1))

    # ---- plate -----------------------------------------------------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    ext = [lx[0] - l_px / 2, lx[-1] + l_px / 2,
           ly[-1] - l_px / 2, ly[0] + l_px / 2]
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 11.0), dpi=300,
                             constrained_layout=True)
    ax = axes[0, 0]
    im = ax.imshow(l_db, cmap="gray", vmin=-22, vmax=-6, extent=ext)
    ax.set_title(f"L-band HH Refined-Lee (dB)\n{L_GRANULE[:44]}...", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")
    ax = axes[0, 1]
    im = ax.imshow(s_db, cmap="gray", vmin=-22, vmax=-6, extent=ext)
    ax.set_title(f"S-band HH Refined-Lee (dB) [{s_pol_mode} RHRH->HH]\n"
                 f"{S_GRANULE[:42]}...", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")
    ax = axes[1, 0]
    vmax = float(np.nanpercentile(np.abs(delta), 99))
    im = ax.imshow(delta, cmap="RdBu_r", vmin=-vmax, vmax=vmax, extent=ext)
    ax.set_title("delta_sigma_sub = L-HH - S-HH (dB, background-matched)",
                 fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")
    ax = axes[1, 1]
    im = ax.imshow(score, cmap="magma", vmin=0,
                   vmax=float(np.nanpercentile(score, 99.5)), extent=ext)
    ax.set_title("S_anom composite score (adaptive indicator)", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82)
    for a in axes.flat:
        a.tick_params(labelsize=6)
    fig.savefig(OUT_PLATE)
    plt.close(fig)

    import scipy, skimage, shapely  # noqa: F401
    OUT_PLATE_MANIFEST.write_text(json.dumps({
        "artifact": str(OUT_PLATE.relative_to(ROOT)),
        "mode": "live same-pass L/S delta (real flight data)",
        "l_granule": L_GRANULE, "s_granule": S_GRANULE,
        "s_pol_mode": s_pol_mode,
        "l_npz_sha256": sha256(OUT_L_NPZ),
        "s_npz_sha256": sha256(s_npz_path),
        "sha256": sha256(OUT_PLATE),
        "synthetic": False, "target": "thar_jaisalmer_core",
        "window": "course_subwindow",
        "software": {"matplotlib": matplotlib.__version__,
                     "numpy": np.__version__, "scipy": scipy.__version__,
                     "scikit-image": skimage.__version__,
                     "shapely": shapely.__version__},
        "utc": utc_now()}, indent=1, sort_keys=True) + "\n")
    print("plate ->", OUT_PLATE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["l", "delta", "all"], default="delta")
    args = ap.parse_args()
    token = (os.environ.get("SUBTERRA_EDL_TOKEN")
             or os.environ.get("EARTHDATA_TOKEN") or "")
    token_file = Path("/home/z/my-project/.edl_token")
    if not token and token_file.exists():
        token = token_file.read_text().strip()
    if args.stage in ("l", "all"):
        stage_l(token)
    if args.stage in ("delta", "all"):
        stage_delta()


if __name__ == "__main__":
    main()
