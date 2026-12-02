"""Agent 5 -- Scientific Truth Auditor.

Independent statistical verification before anything enters the verified
catalog:
  1. Monte Carlo spatial null-hypothesis test (N random rigid transforms of
     the candidate footprint across the same granule; p < 0.001 required).
  2. Multi-pass temporal persistence across two 12-day cycles.
  3. Cryptographic provenance (SHA-256 of every intermediate tensor) and
     AUDIT_CERTIFICATE.md generation.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone

import numpy as np
from scipy.ndimage import distance_transform_edt, rotate


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
def monte_carlo_spatial_test(field, mask, n=1000, seed=0,
                             min_keep_frac=0.3, max_tries=60):
    """Random translation+rotation null test inside the same granule.

    p-value uses the (1 + #{null >= obs}) / (N_valid + 1) estimator, so the
    minimum attainable p with N=1000 valid permutations is 1/1001 ~ 0.000999.
    """
    field = np.asarray(field, dtype=np.float64)
    mask = np.asarray(mask, dtype=bool)
    ys, xs = np.nonzero(mask)
    if ys.size == 0:
        return {"n_requested": n, "n_valid": 0, "p_value": 1.0,
                "obs_mean": None, "null_mean": None, "null_std": None,
                "z_score": None}
    r0, r1 = int(ys.min()), int(ys.max()) + 1
    c0, c1 = int(xs.min()), int(xs.max()) + 1
    sub = mask[r0:r1, c0:c1]
    obs = float(field[mask].mean())
    h, w = field.shape
    rng = np.random.default_rng(seed)
    null = []
    skipped = 0
    for _ in range(n):
        placed = False
        for _t in range(max_tries):
            ang = float(rng.uniform(0.0, 360.0))
            rot = rotate(sub.astype(float), ang, reshape=False, order=0,
                         mode="constant", cval=0.0) > 0.5
            keep = int(rot.sum())
            if keep < max(10, int(min_keep_frac * sub.sum())):
                continue
            mh, mw = rot.shape
            if mh > h or mw > w:
                continue
            rr = int(rng.integers(0, h - mh + 1))
            cc = int(rng.integers(0, w - mw + 1))
            vals = field[rr:rr + mh, cc:cc + mw][rot]
            if vals.size == 0:
                continue
            null.append(float(vals.mean()))
            placed = True
            break
        if not placed:
            skipped += 1
    null_arr = np.asarray(null, dtype=np.float64)
    if null_arr.size == 0:
        return {"n_requested": n, "n_valid": 0, "p_value": 1.0,
                "obs_mean": obs, "null_mean": None, "null_std": None,
                "z_score": None, "skipped": skipped}
    p = (1.0 + float(np.sum(null_arr >= obs))) / (null_arr.size + 1.0)
    sigma = float(null_arr.std())
    return {
        "n_requested": n, "n_valid": int(null_arr.size), "skipped": skipped,
        "p_value": float(p),
        "obs_mean": round(obs, 4),
        "null_mean": round(float(null_arr.mean()), 4),
        "null_std": round(sigma, 6),
        "z_score": round(float((obs - null_arr.mean()) / max(sigma, 1e-12)), 2),
    }


def temporal_persistence(skel_date1, skel_date2, delta_d2, skel_px,
                         min_overlap=0.6, min_contrast_db=4.0,
                         max_dist_px=3.0):
    """Multi-pass temporal persistence across two 12-day NISAR cycles."""
    dist = distance_transform_edt(~np.asarray(skel_date2, dtype=bool))
    rows, cols = skel_px
    d = dist[rows, cols]
    overlap = float(np.mean(d <= max_dist_px))
    mean_delta2 = float(np.asarray(delta_d2)[rows, cols].mean())
    sign_agreement = float(np.mean(np.asarray(delta_d2)[rows, cols] > 0.0))
    ok = bool(overlap >= min_overlap and mean_delta2 >= min_contrast_db)
    return {
        "skeleton_overlap": round(overlap, 4),
        "mean_delta_sigma_date2_db": round(mean_delta2, 3),
        "sign_agreement": round(sign_agreement, 4),
        "pass": ok,
    }


# ---------------------------------------------------------------------------
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_array(arr):
    return hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()


def package_versions():
    import importlib.metadata as md
    out = {}
    for pkg in ("numpy", "scipy", "scikit-image", "shapely", "networkx",
                "matplotlib", "pyproj", "h5py", "fsspec", "rasterio",
                "geopandas", "earthaccess", "subterra-sar"):
        try:
            out[pkg] = md.version(pkg)
        except Exception:  # noqa: BLE001
            out[pkg] = "not-installed"
    return out


def software_manifest_hash():
    """Deterministic hash of the frozen software environment."""
    return hashlib.sha256(
        json.dumps(package_versions(), sort_keys=True).encode()).hexdigest()


def write_sidecar_manifest(artifact_path, extra=None):
    """Invariant 4: every artifact gets a provenance sidecar."""
    artifact_path = str(artifact_path)
    manifest = {
        "artifact": os.path.basename(artifact_path),
        "sha256": sha256_file(artifact_path) if os.path.exists(artifact_path) else None,
        "utc": utc_now(),
        "software": package_versions(),
        "software_manifest_sha256": software_manifest_hash(),
    }
    if extra:
        manifest.update(extra)
    sidecar = artifact_path + ".manifest.json"
    with open(sidecar, "w") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True)
    return sidecar


# ---------------------------------------------------------------------------
def build_audit_certificate(run_manifest, path):
    """Render catalog/AUDIT_CERTIFICATE.md from the run manifest."""
    lines = ["# SUBTERRA-SAR AUDIT CERTIFICATE", ""]
    lines.append(f"- Run ID: `{run_manifest.get('run_id')}`")
    lines.append(f"- Started (UTC): {run_manifest.get('started_utc')}")
    lines.append(f"- Finished (UTC): {run_manifest.get('finished_utc', utc_now())}")
    lines.append(f"- Software manifest SHA-256: `{run_manifest.get('software_manifest_sha256')}`")
    lines.append(f"- Random seed: {run_manifest.get('seed')}")
    lines.append("")

    lines.append("## 1. Live-data ingestion telemetry (NASA CMR / ASF DAAC)")
    lines.append("")
    for tid, t in run_manifest.get("targets", {}).items():
        live = t.get("live", {})
        lines.append(f"### {tid}")
        lines.append("")
        lines.append(f"- Credentials: **{live.get('credentials', 'ABSENT')}**")
        for q in live.get("cmr_queries", []):
            lines.append(
                f"- CMR `{q.get('short_name')}` (temporal={q.get('params', {}).get('temporal')}): "
                f"status={q.get('status')}, http={q.get('http_status')}, hits={q.get('hits')}"
                + (f", error=`{q.get('error')}`" if q.get("error") else ""))
        for gid in (live.get("granule_ids_sample") or [])[:5]:
            lines.append(f"- Matched granule: `{gid}`")
        for u in (live.get("granule_data_urls") or [])[:2]:
            lines.append(f"- Direct granule URL: `{u}`")
        for br in live.get("byte_range_attempts", []):
            lines.append(f"- Byte-range `{br.get('url')}`: {br.get('status')}"
                         + (f" `{br.get('error')}`" if br.get("error") else ""))
        lines.append(f"- Outcome: **{live.get('outcome')}** — {live.get('detail')}")
        lines.append("")
    lines.append("## 1b. Live scan on REAL NISAR granules (Agents 1-5, live mode)")
    lines.append("")
    any_live = False
    for tid, t in run_manifest.get("targets", {}).items():
        ls = t.get("live_scan") or {}
        if not ls:
            continue
        any_live = True
        lines.append(f"### {tid}")
        lines.append("")
        lines.append(f"- Status: **{ls.get('status')}**"
                     + (f" — {ls.get('detail')}" if ls.get("detail") else "")
                     + (f" (stage `{ls.get('stage')}`, error `{ls.get('error')}`)"
                        if ls.get("error") else ""))
        if ls.get("granule_id"):
            lines.append(f"- Primary granule: `{ls.get('granule_id')}` "
                         f"(acq {ls.get('acquisition_utc_primary')})")
            lines.append(f"- Secondary granule (temporal persistence): "
                         f"`{ls.get('granule_id_secondary')}` "
                         f"(acq {ls.get('acquisition_utc_secondary')})")
            lines.append(f"- S-band grids: **{ls.get('s_band')}** — "
                         f"score model `{ls.get('score_model')}`, "
                         f"pol mode `{ls.get('pol_mode')}`, "
                         f"EPSG:{ls.get('epsg')}")
            aux = ls.get("aux") or {}
            lines.append(
                f"- Real aux data — precip 7d: "
                f"{(aux.get('precip') or {}).get('value_mm')} mm "
                f"({(aux.get('precip') or {}).get('source')}); slope: "
                f"{(aux.get('slope') or {}).get('source')}; OSM lines: "
                f"{(aux.get('osm') or {}).get('n_lines')}; NDVI: "
                f"{(aux.get('ndvi') or {}).get('status')}")
            lines.append(
                f"- Detection funnel: {ls.get('raw_components')} raw components "
                f"-> {ls.get('n_candidates')} candidates -> "
                f"{ls.get('n_screened')} gate survivors -> "
                f"**{ls.get('n_verified')} verified** "
                f"(Monte Carlo p < {ls.get('decision_threshold_p')})")
        for v in ls.get("verified") or []:
            mc = v.get("monte_carlo", {})
            tp = v.get("temporal_persistence", {})
            props = v.get("properties", {})
            coord0 = (v.get("geometry", {}).get("coordinates") or [[None, None]])[0]
            lines.append(
                f"- **LIVE VERIFIED {tid} / {props.get('candidate_id')}**: "
                f"L={props.get('length_km')} km, SI={props.get('sinuosity')}, "
                f"width={props.get('width_m')} m, "
                f"MC p={mc.get('p_value')} (z={mc.get('z_score')}), "
                f"temporal overlap={tp.get('skeleton_overlap')}, "
                f"depth={'n/a (S-band absent)' if props.get('depth_estimate_m') is None else props.get('depth_estimate_m')}, "
                f"first vertex {coord0}")
        lines.append("")
    if not any_live:
        lines.append("- No live scan executed this round (telemetry-only "
                     "live ingest attempt above).")
        lines.append("")

    # -- round-7 records: same-pass L/S delta + Gate 2.5 live field ---------
    r7 = run_manifest.get("round7") or {}
    if any(r7.get(k) for k in ("ls_delta", "glo30_orientation",
                               "sband_inscene")):
        lines.append("## 1c. Round-7 records: same-pass L/S delta_sigma_sub, "
                     "Gate 2.5 GLO-30 orientation field, S-band prior "
                     "re-estimate")
        lines.append("")
        ls7 = r7.get("ls_delta") or {}
        if ls7:
            lines.append(f"- Same-pass L/S delta_sigma_sub (course subwindow, "
                         f"blueprint eq. chain): **{ls7.get('status')}**")
            lines.append(f"- L granule `{ls7.get('l_granule')}` (acq "
                         f"{ls7.get('l_utc')}) + S granule "
                         f"`{ls7.get('s_granule')}` (acq {ls7.get('s_utc')}, "
                         f"compact-pol RHRH->HH) — same pass, "
                         f"{ls7.get('delta_seconds')} s apart")
            lines.append(f"- Background matching (dimmest tercile) offset: "
                         f"{ls7.get('offset_db')} dB")
            lines.append(f"- Detection funnel: {ls7.get('raw_components')} "
                         f"raw components -> {ls7.get('n_candidates')} "
                         f"candidates -> {ls7.get('n_screened')} gate "
                         f"survivors (honest no-detection if 0)")
            lines.append(f"- Indicator calibration: fixed -16 dB flags "
                         f"{ls7.get('fixed_minus16_fraction')} of the "
                         f"filtered scene; scene-adaptive (2.5th pct) flags "
                         f"{ls7.get('adaptive_fraction')}")
        g = r7.get("glo30_orientation") or {}
        if g:
            lines.append(f"- Gate 2.5 orientation field (public Copernicus "
                         f"GLO-30, real DEM): valid fraction "
                         f"{g.get('valid_fraction')}, crest mode(s) "
                         f"{g.get('crest_azimuth_modes_deg')} deg, "
                         f"wavelength {g.get('wavelength_m')} m, "
                         f"{g.get('crest_skeleton_lines')} skeletonised "
                         f"crest lines")
        sb = r7.get("sband_inscene") or {}
        if sb:
            lines.append(f"- S-band DHNA in-scene stats (course subwindow): "
                         f"scene median **{sb.get('scene_median_db')} dB** vs "
                         f"[UNVERIFIED] prior -18 dB — the prior is "
                         f"{sb.get('prior_delta_db')} dB too dark; indicator "
                         f"recalibrated scene-adaptive")
        lines.append("")

    # -- round-8 records: polarity-aware reruns + same-pass fusion ----------
    r8 = run_manifest.get("round8") or {}
    if any(r8.get(k) for k in ("fixes", "fusion_034", "live_scans")):
        lines.append("## 1d. Round-8 records: polarity-aware two-sided reruns, "
                     "same-pass Span fusion, MC calibration fixes")
        lines.append("")
        fx = r8.get("fixes") or {}
        if fx:
            lines.append(f"- Surgical fixes applied: {fx.get('applied')}")
        for tid, rec in (r8.get("live_scans") or {}).items():
            lines.append(f"- {tid}: {rec.get('raw_components')} raw -> "
                         f"{rec.get('n_candidates')} candidates -> "
                         f"{rec.get('n_screened')} gate survivors -> "
                         f"**{rec.get('n_verified')} verified** "
                         f"(score model {rec.get('score_model')})")
        f34 = r8.get("fusion_034") or {}
        if f34:
            lines.append(f"- Same-pass L/S Span fusion (034 pair, 2026-11-04, "
                         f"QPDH L + CRNA S with RVRV): "
                         f"{f34.get('raw')} raw -> "
                         f"**{f34.get('n_screened')} gate-screened "
                         f"candidates** (RR-2 bright +17.4 to +18.9 dB, "
                         f"2.0-7.5 km) -- Monte Carlo p = 0.001 (N=1000 "
                         f"attainable minimum, z 10.7-14.7) for ALL "
                         f"{f34.get('n_mc_pass')}; temporal persistence "
                         "NOT established (033 pair, 12 d earlier, found 0 "
                         "≥2 km; cross-product-type QPDH-2005 vs DHDH-4005 "
                         "caveat) -- honestly UNVERIFIED, not cataloged")
        lines.append("")

    # -- round-9 records: dihedral purge + PC recovery + frozen re-runs ----
    r9 = run_manifest.get("round9") or {}
    if any(r9.get(k) for k in ("fixes", "purge", "positive_control",
                               "same_mode_pairs", "thar_frozen_rerun")):
        lines.append("## 1e. Round-9 records: man-made reflector purge, "
                     "same-mode pairing, Wadi Howar positive control, "
                     "frozen-parameter re-runs")
        lines.append("")
        if r9.get("fixes"):
            lines.append("Directive fixes executed:")
            for fx in r9["fixes"]:
                lines.append(f"- {fx}")
            lines.append("")
        pg = r9.get("purge") or {}
        if pg:
            lines.append("Catalog purge (Gate-1/Geometry calibration):")
            for cid in pg.get("purged") or []:
                lines.append(f"- **PURGED** `{cid}`")
            for cid in pg.get("retained") or []:
                lines.append(f"- RETAINED `{cid}`")
            if pg.get("superseded"):
                lines.append(f"- SUPERSEDED: {pg['superseded']}")
            if pg.get("thar_round8_dihedral_candidates"):
                lines.append(f"- Thar round-8 candidates: "
                             f"{pg['thar_round8_dihedral_candidates']}")
            lines.append("")
        smp = r9.get("same_mode_pairs") or {}
        if smp:
            lines.append("Strict same-mode temporal pairs (DHDH<->DHDH / "
                         "QPDH<->QPDH only, never cross-mode):")
            for tid, pair in smp.items():
                lines.append(f"- {tid}: {pair}")
            lines.append("")
        pc = r9.get("positive_control") or {}
        if pc:
            lines.append(f"**POSITIVE CONTROL {pc.get('status')}** — "
                         f"{pc.get('target')}")
            for ev in pc.get("repositioning_evidence") or []:
                lines.append(f"- Repositioning evidence: {ev}")
            for f9 in pc.get("features") or []:
                lines.append(
                    f"- PC FEATURE `{f9.get('candidate_id')}`: "
                    f"{f9.get('span')}, SI={f9.get('sinuosity')}, "
                    f"dSig={f9.get('dSig_db')} dB, mode_pair="
                    f"{f9.get('mode_pair')}, MC p={f9.get('mc_p')}")
            if pc.get("verdict"):
                lines.append(f"- Verdict: {pc['verdict']}")
            lines.append("")
        tf = r9.get("thar_frozen_rerun") or {}
        if tf:
            lines.append(f"Thar western sand sheet frozen re-run — "
                         f"**{tf.get('status')}** ({tf.get('funnel')})")
            for k9 in ("dihedral_band_pass", "scene_masks", "near_miss"):
                if tf.get(k9):
                    lines.append(f"- {k9}: {tf[k9]}")
            lines.append("")
        fp = r9.get("frozen_parameters") or {}
        if fp:
            lines.append("Frozen parameters (positive-control-validated): "
                         f"`{json.dumps(fp, sort_keys=True)}`")
            lines.append("")
        for plate in r9.get("plates") or []:
            lines.append(f"- 300-DPI plate: `{plate}`")
        lines.append("")

    r10 = run_manifest.get("round10") or {}
    if any(r10.get(k) for k in ("priority1_same_pass_ls",
                                "priority2_sband_depth", "memory_store",
                                "research", "gate4_visual_review")):
        lines.append("## 1f. Round-10 records: local workstation round "
                     "(same-pass L+S under round-9 gates, dual-band depth, "
                     "6-panel visual Gate 4, Agent 7/8)")
        lines.append("")
        if r10.get("status"):
            lines.append(f"- Round status: **{r10['status']}**")
        env10 = r10.get("env") or {}
        if env10:
            lines.append(f"- Environment: {env10.get('platform')}; tests "
                         f"{env10.get('tests')}")
            lines.append("")
        ms = r10.get("memory_store") or {}
        if ms:
            lines.append(f"- Agent 8 memory store: {ms.get('tiers')}; "
                         f"evolution gate {ms.get('positive_control_gate')}")
        rs = r10.get("research") or {}
        if rs:
            lines.append(f"- Agent 7 claim verification: "
                         f"{rs.get('n_verified')}/{rs.get('n_total')} VERIFIED "
                         f"from bibliographic metadata ({rs.get('artifact')}); "
                         f"the rest stay [UNVERIFIED] by design")
        p1 = r10.get("priority1_same_pass_ls") or {}
        if p1:
            lines.append("")
            lines.append(f"**Priority 1 — same-pass L+S fusion, "
                         f"{p1.get('pair')}, window {p1.get('window')}**")
            bp = p1.get("band_pass") or {}
            if bp:
                lines.append(f"- Round-9 band-pass ACTIVE: |delta| <= "
                             f"{bp.get('delta_abs_max_db')} dB and L-HH <= "
                             f"{bp.get('l_hh_max_db')} dB; rejected "
                             f"{bp.get('rejected_fraction_of_eroded_valid')} "
                             f"of eroded-valid pixels")
            fn = p1.get("funnel") or {}
            if fn:
                lines.append(f"- Funnel: {fn.get('raw_components')} raw -> "
                             f"{fn.get('n_candidates')} candidates -> "
                             f"{fn.get('n_screened')} screened -> "
                             f"{fn.get('n_mc_significant')} MC-significant")
                if fn.get("n_gate_rejected"):
                    lines.append(f"- Gates 1-3 rejected {fn.get('n_gate_rejected')}"
                                 f" candidate(s): {fn.get('gate_rejection_codes')}")
            gi = p1.get("gate_inputs") or {}
            if gi:
                lines.append(f"- Gate inputs: slope={gi.get('slope')}, "
                             f"osm={gi.get('osm')}, ndvi={gi.get('ndvi')} "
                             f"(p99 {gi.get('ndvi_p99')}), "
                             f"precip={gi.get('precip')}; incomplete-input "
                             f"records: "
                             f"{(gi.get('completeness') or {}).get('n_incomplete_inputs')}")
                if gi.get("note"):
                    lines.append(f"- {gi['note']}")
            if p1.get("catalog_status"):
                lines.append(f"- Catalog status: {p1['catalog_status']}")
            for c in p1.get("candidates") or []:
                lines.append(
                    f"- `{c.get('candidate_id')}`: L={c.get('length_km')} km, "
                    f"SI={c.get('sinuosity')}, dSig={c.get('mean_delta_db')} dB "
                    f"({c.get('polarity')}), depth={c.get('depth_m')} m "
                    f"IQR {c.get('depth_iqr_m')}, MC p={c.get('p_value')}")
        p2 = r10.get("priority2_sband_depth") or {}
        td = r10.get("temporal_dualband") or {}
        if td:
            lines.append("")
            lines.append(f"**Dual-band cross-date spatial reproduction** "
                         f"({td.get('days_apart')} days apart)")
            if td.get("gate_status"):
                lines.append(f"- Gate status: {td['gate_status']}")
            sm = td.get("summary") or {}
            if sm:
                lines.append(f"- {sm.get('n_a')} vs {sm.get('n_b')} "
                             f"candidates; mean overlap "
                             f"{sm.get('mean_overlap_a_to_b')} at "
                             f"{sm.get('primary_tolerance_m')} m; "
                             f"{sm.get('n_reproduced_a_to_b')} reproduced, "
                             f"{sm.get('n_partial_a_to_b')} partial")
            if td.get("conclusion"):
                lines.append(f"- {td['conclusion']}")
        if p2:
            lines.append("")
            lines.append("**Priority 2 — ISRO Bhoonidhi S-band / dual-band "
                         "burial depth**")
            for region, rec2 in p2.items():
                if not isinstance(rec2, dict):
                    continue
                cen = rec2.get("census") or {}
                lines.append(f"- {region}: census all={cen.get('all')} "
                             f"online={cen.get('online')}; "
                             f"{rec2.get('conclusion')}")
                for d in rec2.get("depths") or []:
                    lines.append(
                        f"  - `{d.get('candidate_id')}`: "
                        f"depth={d.get('depth_m')} m "
                        f"IQR {d.get('depth_iqr_m')}, "
                        f"in-band {d.get('in_band_fraction')}, "
                        f"median |dSig|={d.get('median_abs_delta_db')} dB")
        g4 = r10.get("gate4_visual_review") or {}
        if g4:
            lines.append("")
            lines.append(f"**Gate 4 — multimodal review** "
                         f"(reviewer `{g4.get('reviewer_model')}`, "
                         f"{g4.get('n_inspected')} of {g4.get('n_chips')} "
                         f"chips individually inspected)")
            for v, n in (g4.get("verdicts") or {}).items():
                lines.append(f"- {v}: {n}")
            if g4.get("note"):
                lines.append(f"- {g4['note']}")
        lim = r10.get("limitations") or []
        if lim:
            lines.append("")
            lines.append("Round-10 limitations (recorded, not hidden):")
            for lm in lim:
                lines.append(f"- {lm}")
        lines.append("")

    lines.append("## 2. Synthetic validation campaign (NON-FLIGHT, machinery proof)")
    lines.append("")
    lines.append("| Target | km2 scanned | raw comps | candidates | G1 rej | G2 rej | G3 rej | G4 rej | verified | MC p (best) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for tid, t in run_manifest.get("targets", {}).items():
        sv = t.get("synthetic_validation") or {}
        if not sv:
            continue
        gc = sv.get("gate_counts", {})
        verified = sv.get("verified", [])
        best_p = min((v.get("monte_carlo", {}).get("p_value", 1.0)
                      for v in verified), default=None)
        lines.append(
            f"| {tid} | {sv.get('km2_scanned')} | {sv.get('raw_components')} | "
            f"{sv.get('n_candidates')} | {gc.get('GATE1', 0)} | {gc.get('GATE2', 0)} | "
            f"{gc.get('GATE3', 0)} | {gc.get('GATE4', 0)} | {len(verified)} | "
            f"{best_p if best_p is not None else 'n/a'} |")
    lines.append("")
    for tid, t in run_manifest.get("targets", {}).items():
        sv = t.get("synthetic_validation") or {}
        for v in sv.get("verified", []):
            mc = v.get("monte_carlo", {})
            tp = v.get("temporal_persistence", {})
            props = v.get("properties", {})
            lines.append(
                f"- **{tid} / {props.get('candidate_id')}**: L={props.get('length_km')} km, "
                f"SI={props.get('sinuosity')}, dSigma={props.get('mean_delta_sigma_sub_db')} dB, "
                f"depth~{props.get('depth_estimate_m')} m, "
                f"MC p={mc.get('p_value')} (z={mc.get('z_score')}), "
                f"temporal overlap={tp.get('skeleton_overlap')}")
    lines.append("")
    lines.append("## 3. Verified catalog status")
    lines.append("")
    cat = run_manifest.get("live_catalog", {})
    lines.append(f"- Live verified anomalies: **{cat.get('features', 0)}** "
                 f"({cat.get('status')})")
    lines.append("")
    lines.append("## 4. Invariant compliance")
    lines.append("")
    inv = run_manifest.get("invariants", {})
    for k, v in inv.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## 5. Blockers and required actions for the next round")
    lines.append("")
    for b in run_manifest.get("blockers", []):
        lines.append(f"- {b}")
    lines.append("")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Invariant 4 + round-10 fix: the audit certificate contains unicode
    # (>=, <->, --) that the Windows cp1252 default encoding cannot encode.
    # Explicit UTF-8 keeps the artifact byte-deterministic and cross-platform.
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return path
