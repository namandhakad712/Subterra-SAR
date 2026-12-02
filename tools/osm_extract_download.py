#!/usr/bin/env python3
"""Fetch the Geofabrik Western India extract that backs Gate 1 locally.

Round 10's Gate 1 could not run: every Overpass mirror was unreachable for the
whole window.  This tool downloads the region extract ONCE into
``data/aux/osm/`` (gitignored), records its SHA-256 in a sidecar manifest, and
is resumable (HTTP Range) so an interrupted 223 MB transfer does not restart.

Usage:
    python tools/osm_extract_download.py            # download if missing
    python tools/osm_extract_download.py --force    # re-download
    python tools/osm_extract_download.py --verify   # manifest check only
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

URL_BASE = "https://download.geofabrik.de/asia/india"
# Geofabrik splits India into overlapping "zones" whose coverage is NOT the
# state you might assume: western-zone ends at 25.45 N (no Thar), while
# northern-zone reaches 36 N (Rajasthan included).  The extract is therefore
# chosen per AOI -- see osm_local.pick_extract.
ZONES = {
    "northern": "northern-zone/northern-zone-latest.osm.pbf",
    "western": "western-zone/western-zone-latest.osm.pbf",
}
OUT_DIR = ROOT / "data" / "aux" / "osm"


def _utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def _remote_size(url):
    import requests
    r = requests.head(url, timeout=60, allow_redirects=True)
    r.raise_for_status()
    return int(r.headers.get("Content-Length") or 0)


def download(zone="northern", force=False):
    # explicit read of the intended absolute paths before touching anything
    if not str(OUT_DIR.resolve()).startswith(str(ROOT.resolve())):
        raise SystemExit(f"refusing to write outside the repo: {OUT_DIR}")
    if zone not in ZONES:
        raise SystemExit(f"unknown zone {zone!r}; choose from {sorted(ZONES)}")
    url = f"{URL_BASE}/{ZONES[zone]}"
    out = OUT_DIR / Path(ZONES[zone]).name
    manifest_path = Path(str(out) + ".manifest.json")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if out.exists() and not force:
        size = out.stat().st_size
        if not manifest_path.exists():
            # a file fetched out-of-band (e.g. curl) still gets its provenance
            # manifest, so --verify can distinguish "hash matches" from
            # "no recorded hash at all"
            manifest_path.write_text(json.dumps({
                "utc": _utc_now(), "source": url, "zone": zone,
                "path": str(out.relative_to(ROOT)), "bytes": size,
                "sha256": _sha256(out),
                "note": "manifest backfilled for a file fetched out-of-band",
                "license": "ODbL 1.0 (OpenStreetMap contributors)",
            }, indent=1), encoding="utf-8")
        print(json.dumps({"status": "already present", "path": str(out),
                          "zone": zone, "bytes": size}, indent=1))
        return 0

    import requests
    expected = _remote_size(url)
    have = out.stat().st_size if out.exists() else 0
    if force and out.exists():
        out.unlink()
        have = 0
    headers = {"Range": f"bytes={have}-"} if have else {}
    mode = "ab" if have else "wb"
    t0 = datetime.now(timezone.utc)
    with requests.get(url, headers=headers, stream=True, timeout=120) as r:
        if have and r.status_code == 200:
            mode = "wb"          # server ignored Range: clean restart
            have = 0
        elif have and r.status_code != 206:
            r.raise_for_status()
        r.raise_for_status()
        with open(out, mode) as fh:
            for chunk in r.iter_content(chunk_size=1 << 20):
                if chunk:
                    fh.write(chunk)
    size = out.stat().st_size
    manifest = {
        "utc": _utc_now(),
        "source": url,
        "zone": zone,
        "path": str(out.relative_to(ROOT)),
        "bytes": size,
        "remote_content_length": expected,
        "resumed_from_bytes": have,
        "elapsed_s": round((datetime.now(timezone.utc) - t0).total_seconds(), 1),
        "sha256": _sha256(out),
        "license": "ODbL 1.0 (OpenStreetMap contributors, Geofabrik extract)",
        "purpose": "round-11 Gate 1 local infrastructure index",
    }
    if expected and size != expected:
        manifest["warning"] = (f"size {size} != remote Content-Length {expected}; "
                               "treat the extract as suspect")
    manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps(manifest, indent=1))
    return 0


def verify(zone="northern"):
    out = OUT_DIR / Path(ZONES.get(zone, ZONES["northern"])).name
    manifest_path = Path(str(out) + ".manifest.json")
    if not out.exists():
        print(json.dumps({"status": "MISSING", "path": str(out)}, indent=1))
        return 1
    dig = _sha256(out)
    ok = True
    recorded = None
    if manifest_path.exists():
        recorded = json.loads(manifest_path.read_text(encoding="utf-8")).get("sha256")
        ok = recorded == dig
    print(json.dumps({"status": "OK" if ok else "SHA256_MISMATCH",
                      "zone": zone, "bytes": out.stat().st_size,
                      "sha256": dig, "recorded": recorded}, indent=1))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zone", default="northern", choices=sorted(ZONES))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    return verify(args.zone) if args.verify else download(args.zone, args.force)


if __name__ == "__main__":
    raise SystemExit(main())
