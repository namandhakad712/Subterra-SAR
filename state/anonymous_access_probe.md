# Anonymous Access Probe — Project SubTerra-SAR (Task 3-b)

**Probe window:** 2026-11-29T11:02:27Z – 11:11:14Z UTC · **Sandbox:** Linux x86_64, curl 8.14.1
**Method:** `curl --max-time 20 -sS` (+ `curl -v` stage traces, one aiohttp/fsspec reproduction). No credentials, cookies or tokens were sent or forged. Redirects were followed only where the server itself issued them. Nothing was attempted to bypass authentication — 401/302 responses are recorded as findings.
**Machine-readable twin:** `state/anonymous_access_probe.json` (26 probe records + verdict object).
**Note:** no WebSearch tool exists in this subagent environment; the sample-product sweep (step 5) was done by directly probing known candidate URLs.

## Per-source verdict table

| # | Source | Verdict | Exact blocker / evidence |
|---|--------|---------|--------------------------|
| 1 | **CMR search** (`cmr.earthdata.nasa.gov/search/granules.json`) | **WORKS-ANON** | HTTP 200 anonymously; NISAR_L2_GCOV_V1 CMR-Hits: **Thar 10, Kutch 16, Ladakh 12** (identical to previous session); provisional collection 0 hits in-window. |
| 2 | **ASF Search API** | **WORKS-ANON** (via alias) | Canonical `api.asf.alaska.edu` → `curl: (6) Could not resolve host` (3/3 tries). Alias **`api.daac.asf.alaska.edu/services/search/param`** → HTTP 200 anonymously, **10 GCOV granules over Thar = CMR count**. |
| 3 | **CDSE search** (`catalogue.dataspace.copernicus.eu/odata/v1/Products`) | **WORKS-ANON** | HTTP 200 anonymously; 5 Sentinel-1 GRD products over Thar (e.g. `S1D_IW_GRDH_1SDV_20261022T011639_..._9895_COG.SAFE`, Id `877786d7-3fb8-4823-962c-4e0a85759d3c`, Online=true). Sample URL: `https://catalogue.dataspace.copernicus.eu/odata/v1/Products(877786d7-...)/$value`. |
| 4 | **CDSE download** (`download.dataspace.copernicus.eu/.../$value`) | **NEEDS-AUTH** | Range `GET bytes=0-0` → **HTTP 401 Unauthorized** (`{"trace-id":"4bdcd82e..."}`); HEAD → 405. |
| 5 | **NISAR granule download** (`nisar.asf.earthdatacloud.nasa.gov`, `.h5` + `.iso.xml`) | **NEEDS-AUTH** | Range GET → **HTTP 302 → `https://urs.earthdata.nasa.gov/oauth/authorize?...&app_type=401`**, 0 bytes. Network path to the data host itself is **healthy**: DNS OK (3.169.173.x) → TCP 443 OK → TLS 1.3 OK (Amazon RSA, CN match) → immediate HTTP answer. Anonymous metadata only: HEAD → 303 → presigned CloudFront → **200, content-length 6,660,554,752 (~6.2 GiB), accept-ranges: bytes**. |
| 6 | **NISAR browse files** (`/BROWSE/.../*_LATLON.kml`) | **WORKS-ANON** (browse only) | Range `GET bytes=0-99` → 303 → presigned CloudFront → **HTTP 206 Partial Content**, 100 valid KML bytes. Only anonymously byte-readable objects found anywhere. |
| 7 | **NISAR sample products** | **NONE-FOUND-ANON** | `nisar.jpl.nasa.gov` TCP-unreachable; ASF `/data-sets/sample-data/` 404; `nisar-sample-data.s3[.us-west-2].amazonaws.com` → NoSuchBucket; `sds-n-cumulus-prod-nisar-products.s3.amazonaws.com` → 403 AccessDenied; `/NISAR_SAMPLE/` → 404. |
| 8 | **EDL auth portal** (`urs.earthdata.nasa.gov`) | **UNREACHABLE (TCP)** | DNS OK (198.118.243.33 / 2001:4d0:241a:4081::89) but TCP :443 connect times out after 20 s (IPv4 + IPv6, multiple probes). |
| 9 | `nisar.jpl.nasa.gov` | **UNREACHABLE (TCP)** | DNS OK (128.149.125.102), TCP :443 timeout. |
| 10 | `asf.alaska.edu` | **REACHABLE** | HTTP 200. |

## Where exactly does the NISAR host fail?

**It doesn't fail at the network layer at all** (today): DNS → TCP → TLS 1.3 all succeed, and the server answers in <2 s. The barrier is the **HTTP application layer**:

```
GET /NISAR/NISAR_L2_GCOV_V1/<granule>.h5   Range: bytes=0-0
 → 302 Location: https://urs.earthdata.nasa.gov/oauth/authorize?...&app_type=401   (auth gate)
 → TCP connect to urs.earthdata.nasa.gov:443 ... Connection timed out after ~20 s  (sandbox egress block)
```

**Root cause of the previous session's `FSTimeoutError` — reproduced and explained.** `aiohttp` with `allow_redirects=False` → instant 302 to URS; with `allow_redirects=True` → `TimeoutError`; through `fsspec.filesystem('https')` → `FSTimeoutError` (byte-identical to `live_byte_range_probe.json` 07:20:42Z). The data host never timed out — the **EDL OAuth redirect target is TCP-blackholed** from this sandbox.

## What this means for the mission

- **Can live SAR ingestion proceed without credentials? NO.** Every science-data byte path is auth-gated: NISAR `.h5`/`.iso.xml` GET → EDL OAuth 302; CDSE product GET → 401. All three catalogues happily serve **search** results anonymously (CMR 10/16/12, ASF 10 GCOV Thar, CDSE 5 S1 GRD Thar), so discovery telemetry remains fully functional, but **zero science bytes** can be fetched anonymously. The only anonymous byte-range download that exists is NISAR **browse KML** (HTTP 206) — footprint overlays, not science-grade backscatter.
- **Credentials alone will not fix it.** The standard Earthdata Login OAuth redirect lands on `urs.earthdata.nasa.gov`, which is TCP-unreachable from this sandbox. Even with valid EDL credentials, `asf_stream.py`'s `open_https()` flow cannot complete the handshake. Needed: **(a)** free EDL credentials *and* **(b)** sandbox egress to `urs.earthdata.nasa.gov:443` (plus a DNS fix or hosts-entry for `api.asf.alaska.edu` if that API is to be used directly — `api.daac.asf.alaska.edu` works today).
- **Deliberate non-action recorded:** the HEAD request mints a presigned CloudFront URL for the `.h5`; we did **not** reuse it for a body GET, since the GET path is explicitly auth-gated — that would be bypassing the operator's access control, which this probe was forbidden to attempt.
- **Recommended next actions:** ① request egress to `urs.earthdata.nasa.gov:443`; ② provision EDL credentials (env/`~/.netrc` — already supported by `asf_stream.py`); ③ keep anonymous CMR/ASF search as the live-telemetry channel and use browse-KML 206 as the anonymous byte smoke-test; ④ if EDL egress stays closed, fall back to CDSE with registered CDSE credentials for Sentinel-1 cross-checks (search already anonymous).
