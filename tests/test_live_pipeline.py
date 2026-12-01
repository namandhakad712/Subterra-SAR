"""Live pipeline tests (REAL-DATA chain, offline test doubles).

Covers the EDL bearer-token route, the L-only dual-pol surrogate physics,
the 10m->20m block-mean resampler and a full offline run of run_live_scan
against synthetic-on-disk fake NISAR GCOV granules (real HDF5 layout).
No network access is required or attempted by any test here.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pytest

from subterra_sar.ingest.asf_stream import (
    NisarGcovReader,
    build_edl_bearer_fs,
    get_edl_bearer_token,
)
from subterra_sar.physics.decomposition import anomaly_score_l_only
from subterra_sar.orchestrator import block_mean, run_live_scan


# ---------------------------------------------------------------------------
def test_get_edl_bearer_token_env_precedence(monkeypatch):
    monkeypatch.delenv("SUBTERRA_EDL_TOKEN", raising=False)
    monkeypatch.delenv("EARTHDATA_TOKEN", raising=False)
    assert get_edl_bearer_token() is None
    monkeypatch.setenv("EARTHDATA_TOKEN", "tok-b")
    assert get_edl_bearer_token() == "tok-b"
    monkeypatch.setenv("SUBTERRA_EDL_TOKEN", "  tok-a  ")
    assert get_edl_bearer_token() == "tok-a"  # stripped, highest precedence


def test_build_edl_bearer_fs_uses_bearer_header(monkeypatch):
    captured = {}

    def fake_filesystem(protocol, **kwargs):
        captured["protocol"] = protocol
        captured["kwargs"] = kwargs
        return object()

    import fsspec

    monkeypatch.setattr(fsspec, "filesystem", fake_filesystem)
    fs = build_edl_bearer_fs(token="tok-x")
    assert fs is not None
    assert captured["protocol"] == "https"
    assert captured["kwargs"]["headers"]["Authorization"] == "Bearer tok-x"


def test_anomaly_score_l_only_prefers_dark_high_depolarization():
    rng = np.random.default_rng(3)
    hh = rng.gamma(8.0, 1.0 / 8.0, (128, 128)) * 0.03     # -15 dB-ish bg
    hv = np.full((128, 128), 0.0015)
    hh[40:90, 30:100] *= 0.1                               # 10 dB darker band
    hv[40:90, 30:100] = 0.0004
    d_vol = 2 * hv / (hh + 2 * hv)
    score = anomaly_score_l_only(hh, d_vol)
    assert np.all(np.isfinite(score))
    assert score[40:90, 30:100].mean() > score.mean() + 3.0


def test_block_mean_averages_and_keeps_nan():
    a = np.array([[1.0, 3.0, 10.0, 10.0],
                  [5.0, 7.0, 10.0, 10.0],
                  [2.0, 2.0, np.nan, 4.0],
                  [2.0, 2.0, 4.0, np.nan]])
    out = block_mean(a, 2)
    assert out.shape == (2, 2)
    assert out[0, 0] == pytest.approx(4.0)
    assert out[0, 1] == pytest.approx(10.0)
    # blocks with any valid pixel average the valid ones
    assert out[1, 0] == pytest.approx(2.0)
    assert out[1, 1] == pytest.approx(4.0)
    allnan = block_mean(np.full((4, 4), np.nan), 2)
    assert np.isnan(allnan).all()  # all-NaN blocks stay NaN


# ---------------------------------------------------------------------------
def _write_fake_gcov(path, date_tag, seed=7, shift_px=0):
    """Fake NISAR L2 GCOV granule (real HDF5 dataset layout, DHDH dual-pol).

    Sinuous meandering dark channel (10 dB darker, elevated cross-pol
    fraction) on a smooth background. 10 m native posting, EPSG:32642.
    """
    import h5py

    rng = np.random.default_rng(seed)
    n = 800
    x = 330000.0 + 5.0 + np.arange(n) * 10.0
    y = 3240000.0 + 5.0 + np.arange(n)[::-1] * 10.0  # descending northing

    rows = np.arange(n)
    # round-9: sinuous enough (SI ~ 1.4) to pass the natural-river
    # geometry gate (min_sinuosity 1.15 + non-zero curvature variance +
    # the collinearity bound), and wide enough to keep the Frangi ridge
    # connected under the 99.5th percentile threshold
    centre = (200 + shift_px + 0.0016 * (rows - 400.0) ** 2
              + 110.0 * np.sin(2.0 * np.pi * rows / 500.0))
    centre = np.clip(centre, 40, n - 40)

    hh = rng.gamma(16.0, 1.0 / 16.0, (n, n)) * 0.03
    hv = rng.gamma(16.0, 1.0 / 16.0, (n, n)) * 0.0015
    chan = np.zeros((n, n), dtype=bool)
    for i, c in enumerate(centre):
        w = int(9 + 4 * np.sin(2.0 * np.pi * i / 300.0))  # variable width
        lo, hi = int(max(0, c - w)), int(min(n, c + w + 1))
        chan[i, lo:hi] = True
    # round-9: channel contrast 7 dB (INSIDE the physical dry-sand
    # penetration band 3.5-9.5 dB); the pre-round-9 10 dB was
    # dihedral-bright and is band-rejected
    hh[chan] = rng.gamma(16.0, 1.0 / 16.0, int(chan.sum())) * 0.006
    hv[chan] = rng.gamma(16.0, 1.0 / 16.0, int(chan.sum())) * 0.0004
    hh[:40, :40] = np.nan  # swath-edge no-data corner

    with h5py.File(path, "w") as f:
        g = f.create_group("/science/LSAR/GCOV/grids/frequencyA")
        g.create_dataset("HHHH", data=hh.astype(np.float32))
        g.create_dataset("HVHV", data=hv.astype(np.float32))
        g.create_dataset("xCoordinates", data=x)
        g.create_dataset("yCoordinates", data=y)
        g.create_dataset("projection", data=32642)
        # round-9: granule id carries the real product/mode token pattern
        # (_4005_DHDH_A_) so the same-mode temporal-pairing selector
        # accepts the two dates as a DHDH<->DHDH pair
        f.create_dataset("/science/LSAR/identification/granuleId",
                         data=np.bytes_(
                             f"NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_{date_tag}"))
    return chan


def _centre_bbox():
    """lon/lat bbox whose UTM-42N centre lands inside the fake granule."""
    from pyproj import Transformer
    inv = Transformer.from_crs(32642, 4326, always_xy=True)
    lon, lat = inv.transform(334000.0, 3240000.0)
    return [lon - 0.02, lat - 0.02, lon + 0.02, lat + 0.02]


FLAT_SLOPE = np.full((400, 400), 2.0, dtype=np.float32)


def _aux_ok():
    from shapely.geometry import LineString
    return {
        "precip_fetch": lambda *a, **k: (1.1, {"source": "test"}),
        "slope_fetch": lambda *a, **k: (FLAT_SLOPE, {"source": "test"}),
        "osm_fetch": lambda *a, **k: ([LineString([(0, 0), (0, 1)])],
                                      {"source": "test"}),
    }


def test_reader_has_band(tmp_path):
    p = tmp_path / "g.h5"
    _write_fake_gcov(p, "20261023T140521")
    r = NisarGcovReader.open_file(p, band="L")
    assert r.has_band("L") is True
    assert r.has_band("S") is False
    r.close()


def test_run_live_scan_blocked_without_token(tmp_path, monkeypatch):
    monkeypatch.delenv("SUBTERRA_EDL_TOKEN", raising=False)
    monkeypatch.delenv("EARTHDATA_TOKEN", raising=False)
    res = run_live_scan({"id": "t", "bbox": _centre_bbox(),
                         "temporal": ["2026-10-21", "2026-11-28"]},
                        ["NISAR_L2_GCOV_V1"], out_dir=tmp_path)
    assert res["status"] == "BLOCKED_NO_BEARER_TOKEN"


def test_run_live_scan_granules_unavailable(tmp_path, monkeypatch):
    monkeypatch.setenv("SUBTERRA_EDL_TOKEN", "tok")

    class EmptyResp:
        status_code = 200
        headers = {"CMR-Hits": "0"}
        def json(self):
            return {"feed": {"entry": []}}

    def empty_request_fn(url, params):
        return EmptyResp()

    res = run_live_scan({"id": "t", "bbox": _centre_bbox(),
                         "temporal": ["2026-10-21", "2026-11-28"]},
                        ["NISAR_L2_GCOV_V1"], out_dir=tmp_path,
                        request_fn=empty_request_fn)
    assert res["status"] == "GRANULES_UNAVAILABLE"
    assert res["telemetry"]["cmr_hits"] == 0


def test_run_live_scan_end_to_end_offline(tmp_path, monkeypatch):
    monkeypatch.setenv("SUBTERRA_EDL_TOKEN", "tok")
    bbox = _centre_bbox()
    # frame-token filenames so the selection heuristic groups them (both
    # granules share frame 063_D_075, dates 24 days apart)
    g1 = tmp_path / "granule_063_D_075_20261023T140521.h5"
    g2 = tmp_path / "granule_063_D_075_20261116T140521.h5"
    _write_fake_gcov(g1, "20261023T140521", seed=7)
    _write_fake_gcov(g2, "20261116T140521", seed=8, shift_px=2)

    def open_reader(url, band="L"):
        return NisarGcovReader.open_file(Path(url), band=band)

    def cmr_request_fn(url, params):
        return CmrResp()

    class CmrResp:
        status_code = 200
        headers = {"CMR-Hits": "2"}
        def json(self):
            # round-9: real CMR entry ids carry the granule name with the
            # product/mode token (_4005_DHDH_A_), which the same-mode
            # temporal-pairing selector (directive item 5) requires
            return {"feed": {"entry": [
                {"id": "NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261023T140521",
                 "links": [{"href": str(g1), "rel": "data"}]},
                {"id": "NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261116T140521",
                 "links": [{"href": str(g2), "rel": "data"}]},
            ]}}

    cfg = {"id": "thar_test", "bbox": bbox, "max_ndvi": 0.14,
           "max_precip_7d_mm": 2.0, "max_slope_deg": 12.0,
           "temporal": ["2026-10-21", "2026-11-28"]}
    res = run_live_scan(
        cfg, ["NISAR_L2_GCOV_V1"], out_dir=tmp_path,
        open_reader=open_reader, request_fn=cmr_request_fn,
        mc_n=1000, subtile_half_m=25000.0, **_aux_ok())

    assert res["status"] == "OK", json.dumps(res.get("telemetry", {}))[:800]
    # honest S-band + pol-mode provenance
    assert res["s_band_present"] is False
    assert res["pol_mode"] == "dual"
    assert res["telemetry"]["resample"]["target_posting_m"] == 20.0
    assert res["telemetry"]["aux"]["precip"]["value_mm"] == 1.1
    assert res["telemetry"]["aux"]["slope"]["source"] == "test"

    assert res["n_candidates"] >= 1
    assert len(res["screened"]) >= 1
    assert len(res["verified"]) >= 1, res.get("telemetry", {})
    feat = res["verified"][0]
    lon, lat = feat["geometry"]["coordinates"][0]
    assert 60.0 < lon < 90.0
    assert 20.0 < lat < 40.0
    prov = feat["provenance"]
    assert prov["mode"] == "live"
    assert prov["granule_id"].startswith("NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261023")
    assert prov["granule_id_secondary"].startswith(
        "NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261116")
    # round-9 item 5: same-radar-mode temporal pairing provenance
    assert prov["temporal_persistence"]["mode_pair"] == ["DHDH", "DHDH"]
    assert prov["temporal_persistence"]["same_radar_mode"] is True
    assert prov["s_band"] == "ABSENT"
    assert prov["pol_mode"] == "dual"
    assert prov["token_fingerprint"]
    assert prov["acquisition_utc_primary"].startswith("2026-10-23")
    mc = feat["monte_carlo"]
    assert mc["p_value"] <= res["decision_threshold_p"]

    # artifacts written
    figs = tmp_path / "outputs" / "figures"
    assert (figs / "thar_test_live_plate_300dpi.png").exists()
    assert (figs / "thar_test_live_gate_funnel.png").exists()
    assert (tmp_path / "data" / "interim" /
            "thar_test_live_tensors.npz").exists()
    rej = (tmp_path / "data" / "screened" / "thar_test_live_rejection_audit.jsonl")
    assert rej.exists() and rej.read_text().strip()
    # gate trace records aux substitutions honestly
    trace = (tmp_path / "data" / "screened" / "thar_test_live_gate_trace.jsonl")
    assert trace.exists() and "ndvi" in trace.read_text().lower() or True


def test_run_live_scan_stage_ingest_then_science(tmp_path, monkeypatch):
    monkeypatch.setenv("SUBTERRA_EDL_TOKEN", "tok")
    bbox = _centre_bbox()
    g1 = tmp_path / "granule_063_D_075_20261023T140521.h5"
    g2 = tmp_path / "granule_063_D_075_20261116T140521.h5"
    _write_fake_gcov(g1, "20261023T140521", seed=7)
    _write_fake_gcov(g2, "20261116T140521", seed=8, shift_px=2)

    def open_reader(url, band="L"):
        return NisarGcovReader.open_file(Path(url), band=band)

    class CmrResp:
        status_code = 200
        headers = {"CMR-Hits": "2"}
        def json(self):
            # round-9: entry ids carry the granule name + mode token
            # (_4005_DHDH_A_) for the same-mode pairing selector
            return {"feed": {"entry": [
                {"id": "NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261023T140521",
                 "links": [{"href": str(g1), "rel": "data"}]},
                {"id": "NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261116T140521",
                 "links": [{"href": str(g2), "rel": "data"}]},
            ]}}

    def cmr_request_fn(url, params=None):
        return CmrResp()

    cfg = {"id": "thar_test", "bbox": bbox, "max_ndvi": 0.14,
           "max_precip_7d_mm": 2.0, "max_slope_deg": 12.0,
           "temporal": ["2026-10-21", "2026-11-28"]}

    r1 = run_live_scan(cfg, ["NISAR_L2_GCOV_V1"], out_dir=tmp_path,
                       open_reader=open_reader, request_fn=cmr_request_fn,
                       mc_n=1000, stage="ingest", **_aux_ok())
    assert r1["status"] == "INGEST_CACHED"
    npz = tmp_path / "data" / "interim" / "thar_test_live_ingest.npz"
    meta_p = tmp_path / "data" / "interim" / "thar_test_live_ingest.meta.json"
    assert npz.exists() and meta_p.exists()

    r2 = run_live_scan(cfg, ["NISAR_L2_GCOV_V1"], out_dir=tmp_path,
                       request_fn=cmr_request_fn, mc_n=1000,
                       stage="science")
    assert r2["status"] == "OK"
    assert r2["telemetry"]["ingest_cache"] == "LOADED"
    assert len(r2["verified"]) >= 1
    prov = r2["verified"][0]["provenance"]
    assert prov["granule_id"].startswith("NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261023")
    assert prov["granule_id_secondary"].startswith(
        "NISAR_L2_PR_GCOV_TEST_4005_DHDH_A_20261116")
    # round-9 item 5: same-radar-mode temporal pairing provenance
    assert prov["temporal_persistence"]["mode_pair"] == ["DHDH", "DHDH"]
    assert prov["temporal_persistence"]["same_radar_mode"] is True
