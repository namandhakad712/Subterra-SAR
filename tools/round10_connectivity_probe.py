"""Round-10 connectivity probe: CMR / ASF / Bhoonidhi reachability + token.

Never prints secret values -- only presence, length and a short fingerprint
of a SHA-256 hash (the same style as edl_token_fingerprint).
"""
import hashlib
import json
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]


def load_env(path=ROOT / ".env"):
    env = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def fp(tok):
    return hashlib.sha256(tok.encode()).hexdigest()[:12] if tok else None


def probe(name, url, headers=None, timeout=25):
    t0 = time.time()
    try:
        r = requests.get(url, timeout=timeout, headers=headers or {})
        return {"name": name, "http": r.status_code, "elapsed_s": round(time.time() - t0, 1),
                "bytes": len(r.content), "ok": r.status_code < 400}
    except Exception as exc:  # noqa: BLE001
        return {"name": name, "status": "FAILED", "error": f"{type(exc).__name__}: {exc}",
                "elapsed_s": round(time.time() - t0, 1), "ok": False}


def main():
    env = load_env()
    tok = env.get("SUBTERRA_EDL_TOKEN") or env.get("EARTHDATA_TOKEN")
    out = {
        "env_keys_present": sorted(k for k in env if k.isupper()),
        "edl_token_present": bool(tok),
        "edl_token_fingerprint": fp(tok),
        "bhoonidhi_creds_present": bool(env.get("BHOO_USERNAME") and env.get("BHOO_PASSWORD")),
    }
    hdr = {"Authorization": f"Bearer {tok}"} if tok else {}
    out["probes"] = [
        probe("cmr", "https://cmr.earthdata.nasa.gov/search/granules.json"
                     "?short_name=NISAR_L2_GCOV_V1&page_size=1"),
        probe("asf_root", "https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/",
              headers=hdr),
        probe("bhoonidhi_root", "https://bhoonidhi.nrsc.gov.in/", timeout=20),
        probe("copernicus_dem", "https://copernicus-dem-30m.s3.amazonaws.com/?list-type=2&max-keys=1"),
        probe("open_meteo", "https://archive-api.open-meteo.com/v1/archive?latitude=27.2&longitude=70.2"
                            "&start_date=2026-11-01&end_date=2026-11-02&daily=precipitation_sum"),
    ]
    print(json.dumps(out, indent=1))
    return 0 if all(p.get("ok") for p in out["probes"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
