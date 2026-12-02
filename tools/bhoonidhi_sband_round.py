#!/usr/bin/env python3
"""Bhoonidhi S-band round (Agent-1b orchestration; GitHub Actions runner).

Runs an honest census of the NISAR_SSAR_GCOV STAC collection over a target
AOI and, with --mode best-granule, downloads the best-matching Online=Y
granule and extracts the AOI subtile (S-band HH/HV + coordinates).

Credentials come from env BHOO_USERNAME / BHOO_PASSWORD and are NEVER
printed, logged, or written to any output file.

Outputs (repo-root relative):
  state/bhoonidhi_sband_census.json   every matched feature, summarized
  state/bhoonidhi_sband_round.json    round summary + redacted telemetry
  data/bhoonidhi/<item>_subtile.npz   (+ .manifest.json) when downloaded

Zero fabrication: an empty census is recorded as an empty census.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import traceback
from datetime import datetime, timezone

import numpy as np
import yaml

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, os.path.join(_ROOT, "src"))

from subterra_sar.ingest.bhoonidhi import (  # noqa: E402
    BhoonidhiClient,
    BhoonidhiError,
    NISAR_SSAR_GCOV,
    summarize_features,
)


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_target(target_id, config_path):
    with open(config_path) as fh:
        cfg = yaml.safe_load(fh)
    for target in cfg.get("targets", []):
        if target.get("id") == target_id:
            return target
    raise SystemExit(f"unknown target id: {target_id}")


def _feature_center(feat):
    bbox = feat.get("bbox")
    if bbox and len(bbox) == 4:
        return (bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0
    return None


def _pick_best(features, aoi_bbox):
    """Online=Y feature whose bbox centre is closest to the AOI centre;
    ties broken by the latest datetime."""
    aoi_cx = (aoi_bbox[0] + aoi_bbox[2]) / 2.0
    aoi_cy = (aoi_bbox[1] + aoi_bbox[3]) / 2.0
    best, best_key = None, None
    for feat in features:
        props = feat.get("properties") or {}
        if str(props.get("Online", "N")).upper() != "Y":
            continue
        center = _feature_center(feat) or (0.0, 0.0)
        dist = (center[0] - aoi_cx) ** 2 + (center[1] - aoi_cy) ** 2
        stamp = props.get("datetime") or props.get("start_datetime") or ""
        if (best is None or dist < best_key[0]
                or (dist == best_key[0] and stamp > best_key[1])):
            best, best_key = feat, (dist, stamp)
    return best


def _h5_tree_sample(path, max_entries=60):
    """First N dataset/group names -- diagnosis when the layout surprises."""
    import h5py
    lines = []

    def visit(name):
        if len(lines) < max_entries:
            lines.append(name)

    with h5py.File(path, "r") as fh:
        fh.visit(visit)
    return lines[:max_entries]


def _parse_center(text):
    """'lon,lat' -> (lon, lat) floats, or None when absent/malformed."""
    if not text or not isinstance(text, str):
        return None
    parts = [p.strip() for p in text.split(",")]
    if len(parts) != 2:
        return None
    try:
        return float(parts[0]), float(parts[1])
    except ValueError:
        return None


def _windows_for(aoi, subwindow_center, half_m=25000.0):
    """Extraction windows as (label, lon, lat, half_m) tuples: the course-
    informed subwindow (when given) + the full AOI bbox."""
    wins = []
    if subwindow_center is not None:
        wins.append(("course_subwindow", subwindow_center[0],
                     subwindow_center[1], half_m))
    wins.append(("aoi_bbox", (aoi[0] + aoi[2]) / 2.0,
                 (aoi[1] + aoi[3]) / 2.0,
                 max((aoi[2] - aoi[0]) * 111320.0
                     * math.cos(math.radians((aoi[1] + aoi[3]) / 2.0)) / 2.0,
                     (aoi[3] - aoi[1]) * 110540.0 / 2.0)))
    return wins


def _extract_subtile(h5_path, center_lon, center_lat, half_m, out_npz):
    """Read the S-band HH/HV grids over the AOI (WGS84 bbox -> grid CRS)
    and save a compressed NPZ + provenance info dict.

    Full-pol products carry HHHH/HVHV; compact-pol (CRNA) products carry
    RHRH/RHRV/RVRV covariance terms mapped onto HH/HV/VV by the reader
    (pol_mode recorded in the NPZ and the round record; round-6 live
    discovery: state/bhoonidhi_sband_round.json h5_tree_sample).
    """
    from pyproj import Transformer

    from subterra_sar.ingest.asf_stream import NisarGcovReader

    reader = NisarGcovReader.open_file(h5_path, band="S")
    try:
        transformer = Transformer.from_crs(
            "EPSG:4326", f"EPSG:{reader.epsg}", always_xy=True)
        xs, ys = transformer.transform(
            [center_lon - 1e-3, center_lon + 1e-3],
            [center_lat - 1e-3, center_lat + 1e-3])
        del xs, ys  # zone sanity only
        xc, yc = transformer.transform(center_lon, center_lat)
        window = (xc - half_m, yc - half_m, xc + half_m, yc + half_m)
        data = reader.read_bbox(window)
        save = dict(HH=data["HH"], HV=data["HV"], x=data["x"], y=data["y"],
                    epsg=np.int64(data["epsg"]),
                    granule_id=data["granule_id"],
                    pol_mode=reader.pol_mode)
        if "VV" in data:                # CRNA compact RVRV / full-pol VVVV
            save["VV"] = data["VV"]
        np.savez_compressed(out_npz, **save)
        with open(out_npz, "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
        hh = np.asarray(data["HH"], dtype=float)
        hh_db = 10.0 * np.log10(np.maximum(hh, 1e-12))
        return {
            "shape": [int(v) for v in data["HH"].shape],
            "epsg": int(data["epsg"]),
            "granule_id": data["granule_id"],
            "pol_mode": reader.pol_mode,
            "pol_note": reader.pol_note,
            "sha256": sha,
            "valid_fraction": float(np.isfinite(hh).mean()),
            "hh_db_p1_p99": [float(np.nanpercentile(hh_db, 1)),
                             float(np.nanpercentile(hh_db, 99))],
        }
    finally:
        reader.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", default="thar_jaisalmer_core")
    parser.add_argument("--mode", choices=["census-only", "best-granule"],
                        default="census-only")
    parser.add_argument("--date-start", default="2026-07-01")
    parser.add_argument("--date-end", default="2026-11-30")
    parser.add_argument("--item-ids", default=None,
                        help="comma-separated explicit Bhoonidhi item ids "
                             "(best-granule mode); each must be Online=Y in "
                             "the census (e.g. same-pass L+S frame picks)")
    parser.add_argument("--subwindow-center", default=None,
                        help="'lon,lat' course-informed subwindow centre; "
                             "that 50x50 km window is extracted in addition "
                             "to the full AOI bbox")
    parser.add_argument("--config", default=os.path.join(
        _ROOT, "configs", "targets.yaml"))
    parser.add_argument("--census-file", default=None,
                        help="path (repo-relative or absolute) for the census "
                             "JSON; defaults to state/bhoonidhi_sband_census.json "
                             "(round 10: per-AOI censuses so Thar is not "
                             "overwritten when probing Kutch / Wadi Howar)")
    parser.add_argument("--record-file", default=None,
                        help="path for the round record JSON (default "
                             "state/bhoonidhi_sband_round.json); round 10 uses "
                             "one record per AOI")
    args = parser.parse_args()

    target = _load_target(args.target, args.config)
    aoi = [float(v) for v in target["bbox"]]
    dt_range = f"{args.date_start}T00:00:00Z/{args.date_end}T23:59:59Z"
    user = os.environ.get("BHOO_USERNAME", "")
    pwd = os.environ.get("BHOO_PASSWORD", "")
    if not user or not pwd:
        raise SystemExit("BHOO_USERNAME / BHOO_PASSWORD env vars required")

    state_dir = os.path.join(_ROOT, "state")
    os.makedirs(state_dir, exist_ok=True)
    round_rec = {"utc_start": utc_now(), "target": args.target,
                 "aoi_bbox": aoi, "datetime_range": dt_range,
                 "collection": NISAR_SSAR_GCOV, "mode": args.mode,
                 "status": "OK"}
    client = BhoonidhiClient()
    try:
        client.authenticate(user, pwd)
        feats_all, tele_all = client.search_nisar_sband(
            aoi, datetime_range=dt_range, online_only=False,
            limit=500, max_pages=5)
        feats_online, tele_online = client.search_nisar_sband(
            aoi, datetime_range=dt_range, online_only=True,
            limit=500, max_pages=5)
        census = {
            "utc": utc_now(), "target": args.target, "aoi_bbox": aoi,
            "datetime_range": dt_range, "collection": NISAR_SSAR_GCOV,
            "counts": {"all": len(feats_all), "online": len(feats_online)},
            "all_features": summarize_features(feats_all),
            "online_features": summarize_features(feats_online),
            "telemetry": {"all": tele_all, "online_only": tele_online},
        }
        census_path = (args.census_file
                       or os.path.join(state_dir,
                                       "bhoonidhi_sband_census.json"))
        if not os.path.isabs(census_path):
            census_path = os.path.join(_ROOT, census_path)
        os.makedirs(os.path.dirname(census_path), exist_ok=True)
        with open(census_path, "w") as fh:
            json.dump(census, fh, indent=1, sort_keys=True)
        round_rec["census"] = dict(census["counts"])
        round_rec["census_file"] = os.path.relpath(census_path, _ROOT)

        picks = []
        if args.mode == "best-granule":
            raw = (args.item_ids or "").strip()
            ids = ([s.strip() for s in raw.split(",") if s.strip()]
                   or None)
            if ids:
                by_id = {feat.get("id"): feat for feat in feats_all}
                missing = []
                for item_id in ids:
                    feat = by_id.get(item_id)
                    if feat is None:
                        missing.append(item_id)
                    elif str((feat.get("properties") or {}).get(
                            "Online", "N")).upper() == "Y":
                        picks.append(feat)
                round_rec["download_selection"] = {
                    "requested": ids,
                    "selected": [f["id"] for f in picks],
                    "missing_from_census": missing,
                    "note": "explicit --item-ids honored "
                            "(same-pass L+S pairing / frame selection)"}
                if not picks:
                    round_rec["download"] = {
                        "status": "NO_REQUESTED_ONLINE_FEATURES",
                        "note": "none of the requested item ids matched "
                                "an Online=Y census feature"}
            elif not feats_online:
                round_rec["download"] = {
                    "status": "NO_ONLINE_FEATURES",
                    "note": "census matched zero Online=Y items; nothing "
                            "downloaded (zero fabrication)",
                }
            else:
                best = _pick_best(feats_online, aoi)
                if best is None:
                    round_rec["download"] = {"status": "NO_ONLINE_FEATURE"}
                else:
                    picks = [best]
        center = _parse_center(args.subwindow_center)
        if args.mode == "best-granule" and center is None \
                and args.subwindow_center:
            round_rec["subwindow_center_parse"] = {
                "input": args.subwindow_center,
                "status": "IGNORED_MALFORMED"}
        windows = _windows_for(aoi, center)
        round_rec["extraction_windows"] = [
            {"label": w[0], "center_lon": w[1], "center_lat": w[2],
             "half_m": w[3]} for w in windows]
        for feat in picks:
            item_id = feat["id"]
            data_dir = os.path.join(_ROOT, "data", "bhoonidhi")
            os.makedirs(data_dir, exist_ok=True)
            h5_path = os.path.join(data_dir, f"{item_id}.h5")
            entry = {"item_id": item_id}
            round_rec.setdefault("downloads", []).append(entry)
            try:
                dl = client.download(
                    item_id, NISAR_SSAR_GCOV, h5_path,
                    # R11M6: refresh the bearer token and resume the transfer
                    # from its current offset instead of losing the partial file
                    reauth=lambda: client.authenticate(
                        user_id=os.environ["BHOO_USERNAME"],
                        password=os.environ["BHOO_PASSWORD"]))
                entry["download"] = dl
                for label, clon, clat, half in windows:
                    npz = os.path.join(
                        data_dir,
                        f"{item_id}_{label}_subtile.npz")
                    info = _extract_subtile(h5_path, clon, clat, half, npz)
                    entry.setdefault("subtiles", {})[label] = dict(
                        status="OK", path=os.path.relpath(npz, _ROOT), **info)
                    manifest = {
                        "artifact": os.path.relpath(npz, _ROOT),
                        "utc": utc_now(),
                        "source": "bhoonidhi-api.nrsc.gov.in/download",
                        "item_id": item_id,
                        "collection": NISAR_SSAR_GCOV,
                        "window": label, "center_lon": clon,
                        "center_lat": clat, "half_m": half,
                        "mode": "NISAR S-band GCOV subtile (HH/HV)",
                        "sha256": info["sha256"],
                        "shape": info["shape"], "epsg": info["epsg"],
                        "granule_id": info["granule_id"],
                    }
                    with open(npz + ".manifest.json", "w") as fh:
                        json.dump(manifest, fh, indent=1, sort_keys=True)
            except Exception as exc:  # noqa: BLE001
                entry["status"] = "FAILED"
                entry["error"] = f"{type(exc).__name__}: {exc}"
                if os.path.exists(h5_path):
                    try:
                        entry["h5_tree_sample"] = _h5_tree_sample(h5_path)
                    except Exception:  # noqa: BLE001
                        pass
            finally:
                # round-10/11: keep a partial granule whenever the transfer was
                # interrupted for ANY transient reason (timeout, 504, expired
                # token -- R11M6), so the next call RESUMES it with a Range
                # request instead of re-downloading GBs from zero. Only a
                # completed extraction, a not-online product or an oversized
                # product clears the file.
                keep = bool(os.path.exists(h5_path)) and (
                    entry.get("status") == "FAILED"
                    and not any(tag in str(entry.get("error", "")) for tag in
                                ("PRODUCT_NOT_ONLINE", "DOWNLOAD_TOO_LARGE")))
                if os.path.exists(h5_path) and not keep:
                    os.remove(h5_path)  # bounded runner disk
                elif keep:
                    entry["partial_bytes_kept"] = os.path.getsize(h5_path)
    except BhoonidhiError as exc:
        round_rec["status"] = "BHOO_ERROR"
        round_rec["error"] = {"code": exc.code,
                              "message": str(exc).split("] ", 1)[-1]}
    except Exception as exc:  # noqa: BLE001
        round_rec["status"] = "UNEXPECTED_ERROR"
        round_rec["error"] = f"{type(exc).__name__}: {exc}"
        round_rec["traceback_tail"] = traceback.format_exc()[-2000:]
    finally:
        round_rec["utc_end"] = utc_now()
        round_rec["telemetry_redacted"] = client.telemetry
        rec_path = args.record_file or os.path.join(
            state_dir, "bhoonidhi_sband_round.json")
        if not os.path.isabs(rec_path):
            rec_path = os.path.join(_ROOT, rec_path)
        os.makedirs(os.path.dirname(rec_path), exist_ok=True)
        with open(rec_path, "w") as fh:
            json.dump(round_rec, fh, indent=1, sort_keys=True)
        try:
            client.logout()
        except Exception:  # noqa: BLE001
            pass
    print(json.dumps({key: round_rec.get(key)
                      for key in ("status", "census", "download",
                                  "download_selection", "downloads")},
                     indent=1))
    sys.exit(0 if round_rec.get("status") == "OK" else 2)


if __name__ == "__main__":
    main()
