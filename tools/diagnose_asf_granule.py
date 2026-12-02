"""Diagnose why one NISAR granule fails the bearer byte-range route."""
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from subterra_sar.ingest.asf_stream import (  # noqa: E402
    get_edl_bearer_token, resolve_presigned_url,
)

URLS = {
    "033_failing": ("https://nisar.asf.earthdatacloud.nasa.gov/NISAR/"
                    "NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_075_4005_"
                    "DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001/"
                    "NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_"
                    "20261023T140555_P05036_N_F_J_001.h5"),
    "034_control": ("https://nisar.asf.earthdatacloud.nasa.gov/NISAR/"
                    "NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_164_D_075_2005_"
                    "QPDH_A_20261104T140521_20261104T140556_P05036_N_F_J_001/"
                    "NISAR_L2_PR_GCOV_034_164_D_075_2005_QPDH_A_20261104T140521_"
                    "20261104T140556_P05036_N_F_J_001.h5"),
}


def main():
    tok = get_edl_bearer_token()
    print("token present:", bool(tok))
    for name, url in URLS.items():
        print("==", name)
        hdr = {"Authorization": f"Bearer {tok}", "Range": "bytes=0-1023"}
        r = requests.get(url, headers=hdr, timeout=60, allow_redirects=True)
        print("  direct+bearer:", r.status_code, r.text[:120].replace("\n", " ")
              if r.status_code >= 400 else f"{len(r.content)} bytes")
        try:
            pres = resolve_presigned_url(url, tok)
            print("  presign:", "OK", pres.split("?")[0][:70])
            r2 = requests.get(pres, headers={"Range": "bytes=0-1023"},
                              timeout=60)
            print("  presigned range:", r2.status_code, len(r2.content))
        except Exception as exc:  # noqa: BLE001
            print("  presign FAILED:", type(exc).__name__, str(exc)[:160])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
