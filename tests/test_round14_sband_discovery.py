"""Round-14 unit, algorithmic, and provenance tests for NISAR S-band discovery."""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
from pathlib import Path

import numpy as np
import yaml

from subterra_sar.discovery.sband_evolutionary import (
    EvolutionarySBandDetector,
    compute_dune_suppression,
    compute_shoulder_contrast_and_periodicity,
    directional_closing,
    extract_sband_features,
    filter_non_elongated_blobs,
    guided_filter,
    lee_filter,
)

ROOT = Path(__file__).resolve().parents[1]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_synthetic_sband_cube(h: int = 96, w: int = 96, seed: int = 42):
    """Build a synthetic (6, H, W) S-band cube in Candidate-463 channel order:
    [HH_monsoon_dB, HV_monsoon_dB, rho_monsoon, HH_dry1_dB, HV_dry1_dB, rho_dry1]."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]

    # Smooth sand-sheet background: HH ~ -11.2 dB, HV ~ -15.2 dB, |rho| ~ 0.14
    hh_d = -11.2 + rng.normal(0.0, 0.30, size=(h, w))
    hv_d = -15.2 + rng.normal(0.0, 0.30, size=(h, w))
    rho_d = np.clip(0.14 + rng.normal(0.0, 0.012, size=(h, w)), 0.03, 0.45)

    # Sinuous dark paleochannel crossing horizontally (width ~ 4 px)
    center_y = h * 0.50 + 8.0 * np.sin(2.0 * np.pi * xx / (w * 0.85))
    chan_mask = np.abs(yy - center_y) <= 2.0
    hh_d = np.where(chan_mask, hh_d - 3.8, hh_d)
    hv_d = np.where(chan_mask, hv_d - 2.6, hv_d)
    rho_d = np.where(chan_mask, np.clip(rho_d - 0.035, 0.03, 0.4), rho_d)

    # Monsoon pass with realistic seasonal offset over background, stable over paleochannel
    hh_m = hh_d + rng.normal(0.15, 0.25, size=(h, w))
    hv_m = hv_d + rng.normal(0.15, 0.25, size=(h, w))
    rho_m = np.clip(rho_d + rng.normal(0.0, 0.01, size=(h, w)), 0.03, 0.45)

    cube = np.stack([hh_m, hv_m, rho_m, hh_d, hv_d, rho_d], axis=0).astype(np.float32)
    return cube, chan_mask


def test_primitive_filters_and_morphology():
    rng = np.random.default_rng(7)
    pwr = np.abs(rng.normal(1.0, 0.2, size=(40, 40))) + 0.1
    desp = lee_filter(pwr, size=5, n_looks=5.0)
    assert desp.shape == pwr.shape
    assert np.all(np.isfinite(desp))
    assert float(desp.std()) < float(pwr.std())

    gf = guided_filter(desp, desp, r=2, eps=0.03)
    assert gf.shape == desp.shape
    assert np.all(np.isfinite(gf))

    # Directional closing bridges a 2-px gap along a horizontal line
    line = np.zeros((32, 32), dtype=bool)
    line[16, 4:14] = True
    line[16, 16:26] = True
    closed = directional_closing(line, length=7, n_angles=8)
    assert closed[16, 14] and closed[16, 15]

    # Isoperimetric filter keeps thin elongated feature and drops compact circle
    mask = np.zeros((64, 64), dtype=bool)
    yy, xx = np.mgrid[0:64, 0:64]
    mask[(yy - 16) ** 2 + (xx - 16) ** 2 <= 36] = True  # compact disk (area ~113)
    mask[48:50, 4:60] = True  # elongated strip (area 112, high P^2/A)
    filtered = filter_non_elongated_blobs(mask, min_area=60, min_p2a=28.0)
    assert not filtered[16, 16], "compact circular blob must be rejected"
    assert filtered[48, 30], "elongated curvilinear strip must be preserved"


def test_shoulder_contrast_and_dune_suppression_physics():
    # Periodic diagonal dune stripes should yield stronger suppression (lower weight) than uniform field
    yy, xx = np.mgrid[0:80, 0:80]
    dunes = np.sin(2.0 * np.pi * (xx + yy) / 14.0).astype(np.float32)
    flat = np.zeros((80, 80), dtype=np.float32)
    coh_d, pen_d, wt_d = compute_dune_suppression(dunes)
    coh_f, pen_f, wt_f = compute_dune_suppression(flat)
    assert coh_d.shape == dunes.shape and pen_d.shape == dunes.shape and wt_d.shape == dunes.shape
    assert float(wt_d.mean()) < float(wt_f.mean())
    assert float(pen_d.mean()) > float(pen_f.mean())

    # Dark trough flanked by symmetric shoulders should show positive prominence
    trough = np.full((64, 64), -11.0, dtype=np.float32)
    trough[30:34, :] = -14.5
    res_radii, max_periodic = compute_shoulder_contrast_and_periodicity(
        trough, radii=(4, 7, 11, 16, 22, 28), n_angles=12
    )
    assert len(res_radii) == 5
    assert max(float(r[32, 32]) for r in res_radii) > 2.0
    assert max_periodic.shape == trough.shape


def test_feature_extraction_and_detector_roundtrip():
    cube, chan_mask = _make_synthetic_sband_cube(h=80, w=80, seed=42)
    out = extract_sband_features(cube)
    assert "feats" in out
    assert out["feats"].shape == (80, 80, 37)
    assert np.all(np.isfinite(out["feats"]))
    for key in ("hh_sm", "rho_sm", "prom_max", "dune_weight", "dune_periodicity"):
        assert key in out and out[key].shape == (80, 80)

    neg_mask = np.zeros((80, 80), dtype=bool)
    neg_mask[:22, :] = True
    neg_mask[58:, :] = True
    neg_mask &= ~chan_mask

    det = EvolutionarySBandDetector(seed=42)
    det.fit(
        np.stack([cube], axis=0),
        np.stack([chan_mask.astype(np.uint8)], axis=0),
        np.stack([neg_mask.astype(np.uint8)], axis=0),
    )

    prob1 = det.predict_proba(cube)
    prob2 = det.predict_proba(cube)
    assert prob1.shape == (80, 80)
    assert np.all(np.isfinite(prob1))
    assert np.all((prob1 >= 0.0) & (prob1 <= 1.0))
    assert np.allclose(prob1, prob2, atol=1e-7)
    # Channel pixels must score strictly higher than background negative pixels
    assert float(prob1[chan_mask].mean()) > 0.01
    assert float(prob1[chan_mask].mean()) > 100.0 * max(float(prob1[neg_mask].mean()), 1e-6)


def test_round14_catalog_and_sidecar_provenance():
    geo_path = ROOT / "catalog" / "round14_sband_verified_reaches.geojson"
    csv_path = ROOT / "catalog" / "round14_sband_verified_reaches.csv"
    cmp_path = ROOT / "catalog" / "round14_sband_corridor_comparison.csv"

    for p in (geo_path, csv_path, cmp_path):
        assert p.exists(), f"missing {p}"
        man_path = Path(str(p) + ".manifest.json")
        assert man_path.exists(), f"missing sidecar {man_path}"
        man = json.loads(man_path.read_text(encoding="utf-8"))
        assert man["sha256"] == _sha256(p), f"SHA-256 mismatch for {p.name}"

    gj = json.loads(geo_path.read_text(encoding="utf-8"))
    feats = gj["features"]
    assert len(feats) == 18
    ids = [f["properties"]["reach_id"] for f in feats]
    assert ids == [f"R{i:02d}" for i in range(1, 19)]

    total_len = 0.0
    for f in feats:
        props = f["properties"]
        assert props["verification_tier"] == "SBAND_UNSEEN_T2_TRANSECT_VERIFIED_PENDING_GATE4"
        assert props["depth_estimate_m"] is None
        assert props["t2_prominence_db"] >= 0.85
        assert props["stability_12d_frac"] >= 0.65
        assert props["hh_t2_db"] <= -10.5
        assert props["rho_t2"] <= 0.17
        assert f["geometry"]["type"] == "LineString"
        assert len(f["geometry"]["coordinates"]) == 3
        total_len += float(props["length_km"])
    assert abs(total_len - 23.42) < 0.05

    with csv_path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 18

    with cmp_path.open(encoding="utf-8") as fh:
        cmp_rows = list(csv.DictReader(fh))
    assert len(cmp_rows) == 5


def test_round14_experiment_archive_figures_and_memory():
    exp_dir = ROOT / "experiments" / "round14_sband_cd"
    for req in (
        "experiment_plan.md",
        "starter_notebook.ipynb",
        "candidate_463_solution.py",
        "candidate_463.ipynb",
        "candidates_all_986.csv",
        "search_summary.json",
        "analysis_report.html",
    ):
        p = exp_dir / req
        assert p.exists() and p.stat().st_size > 0, f"missing or empty {p}"

    summary = json.loads((exp_dir / "search_summary.json").read_text(encoding="utf-8"))
    assert summary["n"] == 986
    assert summary["best"]["id"] == "463"
    assert abs(summary["best"]["score"] - 0.622277) < 1e-6
    assert abs(summary["starter"]["score"] - 0.415345) < 1e-6

    with (exp_dir / "candidates_all_986.csv").open(encoding="utf-8") as fh:
        cand_rows = list(csv.DictReader(fh))
    assert len(cand_rows) == 986

    # All 8 Round-14 figures + SHA-256 sidecars
    figs = sorted((ROOT / "outputs" / "figures").glob("round14_fig*.png"))
    assert len(figs) == 8
    for fig in figs:
        man = Path(str(fig) + ".manifest.json")
        assert man.exists(), f"missing manifest for {fig.name}"
        assert json.loads(man.read_text(encoding="utf-8"))["sha256"] == _sha256(fig)

    # 4-tier memory store Round-14 additions
    db = sqlite3.connect(str(ROOT / "state" / "memory" / "1_episodic_runs.sqlite"))
    try:
        n_r14_runs = db.execute("SELECT COUNT(*) FROM round14_cd_runs").fetchone()[0]
        n_r14_reaches = db.execute("SELECT COUNT(*) FROM round14_sband_reaches").fetchone()[0]
        n_r9_verified = db.execute("SELECT COUNT(*) FROM verified").fetchone()[0]
    finally:
        db.close()
    assert n_r14_runs >= 1
    assert n_r14_reaches == 18
    assert n_r9_verified == 6

    sem = json.loads((ROOT / "state" / "memory" / "2_semantic_knowledge.json").read_text(encoding="utf-8"))
    assert "round14_sband_evolutionary_priors" in sem

    fail = yaml.safe_load((ROOT / "state" / "memory" / "3_failure_registry.yaml").read_text(encoding="utf-8"))
    ids = {m["id"] for m in fail.get("mistakes", [])}
    for code in ("R14M1", "R14M2", "R14M3"):
        assert code in ids

    evo = json.loads((ROOT / "state" / "memory" / "4_evolution_generation.json").read_text(encoding="utf-8"))
    assert evo["generation"] >= 2
    assert "round14_sband_cd_evolution" in evo


def test_round14_record_manifest_and_certificate():
    rec = json.loads((ROOT / "state" / "round14_record.json").read_text(encoding="utf-8"))
    assert rec["round"] == 14
    assert rec["experiment"]["best_id"] == "463"
    assert abs(rec["experiment"]["best_cloud_score"] - 0.622277) < 1e-6
    assert abs(rec["experiment"]["best_local_score"] - 0.622206) < 1e-6
    assert rec["catalogs"]["round9_catalog_changed"] is False
    assert rec["catalogs"]["round14_sband_reaches_count"] == 18

    manifest = json.loads((ROOT / "state" / "run_manifest.json").read_text(encoding="utf-8"))
    assert "round14" in manifest
    assert manifest["round14"]["best_candidate_id"] == "463"
    assert manifest["round14"]["round9_catalog_changed"] is False

    cert = (ROOT / "catalog" / "AUDIT_CERTIFICATE.md").read_text(encoding="utf-8")
    assert "<!-- ROUND14:BEGIN -->" in cert
    assert "<!-- ROUND14:END -->" in cert
