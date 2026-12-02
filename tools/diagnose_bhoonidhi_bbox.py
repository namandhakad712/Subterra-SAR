"""Diagnose the Sahara Bhoonidhi census 406/404: print the server's message."""
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from subterra_sar.ingest.bhoonidhi import BhoonidhiClient, NISAR_SSAR_GCOV


def load_env():
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main():
    env = load_env()
    c = BhoonidhiClient()
    c.authenticate(env["BHOO_USERNAME"], env["BHOO_PASSWORD"])
    url = f"{c._base}/data/search"
    boxes = {
        "sahara_wadihowar": [30.4, 17.85, 31.1, 18.4],
        "thar_control": [70.35, 26.65, 71.15, 27.35],
        "kutch_control": [69.40, 23.85, 70.20, 24.40],
        "sahara_shifted_india": [78.0, 20.0, 78.3, 20.2],
    }
    for name, bbox in boxes.items():
        body = {"collections": [NISAR_SSAR_GCOV], "bbox": bbox,
                "datetime": "2026-09-01T00:00:00Z/2026-12-01T23:59:59Z",
                "limit": 5}
        r = requests.post(url, json=body, headers=c._auth_headers(),
                          timeout=40)
        print(f"== {name} bbox={bbox} -> HTTP {r.status_code}")
        print("   body:", r.text[:300].replace("\n", " "))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
