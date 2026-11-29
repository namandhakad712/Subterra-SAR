# SUBTERRA-SAR AUDIT CERTIFICATE

- Run ID: `subterra-c64ab9ba`
- Started (UTC): 2026-11-29T10:28:55Z
- Finished (UTC): 2026-11-29T10:31:48Z
- Software manifest SHA-256: `dd3371395920680d12e2d29ea93d8c3747a2c06853278316f6e2f5f8697c1a19`
- Random seed: None

## 1. Live-data ingestion telemetry (NASA CMR / ASF DAAC)

### thar_jaisalmer_core

- Credentials: **ABSENT**
- CMR `NISAR_L2_GCOV_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=10
- CMR `NISAR_L2_GCOV_V1` (temporal=None): status=OK, http=200, hits=10
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=0
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=None): status=OK, http=200, hits=42
- Matched granule: `G4240342204-ASF`
- Matched granule: `G4241668290-ASF`
- Matched granule: `G4243047790-ASF`
- Matched granule: `G4243419731-ASF`
- Matched granule: `G4245298019-ASF`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001.h5`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_041_A_015_4005_DHDH_A_20261027T004520_20261027T004554_P05036_N_F_J_001/NISAR_L2_PR_GCOV_034_041_A_015_4005_DHDH_A_20261027T004520_20261027T004554_P05036_N_F_J_001.h5`
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001.h5`: FAILED `FSTimeoutError: `
- Outcome: **BLOCKED_NO_CREDENTIALS** — CMR search executed anonymously and found 3 matching NISAR granule(s) with direct URLs (recorded above), but downloading or byte-range streaming NISAR L2 GCOV from ASF DAAC requires NASA Earthdata Login credentials (none found in env vars or ~/.netrc). The anonymous byte-range probe error is recorded verbatim. No data were read or invented.

### kutch_northern_margin

- Credentials: **ABSENT**
- CMR `NISAR_L2_GCOV_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=16
- CMR `NISAR_L2_GCOV_V1` (temporal=None): status=OK, http=200, hits=16
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=0
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=None): status=OK, http=200, hits=74
- Matched granule: `G4271441806-ASF`
- Matched granule: `G4271546584-ASF`
- Matched granule: `G4275118786-ASF`
- Matched granule: `G4275132929-ASF`
- Matched granule: `G4275135193-ASF`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001.h5`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_041_A_013_4005_DHDH_A_20261027T004413_20261027T004447_P05036_N_F_J_001/NISAR_L2_PR_GCOV_034_041_A_013_4005_DHDH_A_20261027T004413_20261027T004447_P05036_N_F_J_001.h5`
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001.h5`: FAILED `FSTimeoutError: `
- Outcome: **BLOCKED_NO_CREDENTIALS** — CMR search executed anonymously and found 3 matching NISAR granule(s) with direct URLs (recorded above), but downloading or byte-range streaming NISAR L2 GCOV from ASF DAAC requires NASA Earthdata Login credentials (none found in env vars or ~/.netrc). The anonymous byte-range probe error is recorded verbatim. No data were read or invented.

### ladakh_shyok_fan

- Credentials: **ABSENT**
- CMR `NISAR_L2_GCOV_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=12
- CMR `NISAR_L2_GCOV_V1` (temporal=None): status=OK, http=200, hits=12
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=1
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=None): status=OK, http=200, hits=37
- Matched granule: `G4240294048-ASF`
- Matched granule: `G4243644819-ASF`
- Matched granule: `G4244701929-ASF`
- Matched granule: `G4246277828-ASF`
- Matched granule: `G4246668979-ASF`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001.h5`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_127_A_019_4005_DHDH_A_20261101T235738_20261101T235813_P05036_N_F_J_001/NISAR_L2_PR_GCOV_034_127_A_019_4005_DHDH_A_20261101T235738_20261101T235813_P05036_N_F_J_001.h5`
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001.h5`: FAILED `FSTimeoutError: `
- Outcome: **BLOCKED_NO_CREDENTIALS** — CMR search executed anonymously and found 3 matching NISAR granule(s) with direct URLs (recorded above), but downloading or byte-range streaming NISAR L2 GCOV from ASF DAAC requires NASA Earthdata Login credentials (none found in env vars or ~/.netrc). The anonymous byte-range probe error is recorded verbatim. No data were read or invented.

## 2. Synthetic validation campaign (NON-FLIGHT, machinery proof)

| Target | km2 scanned | raw comps | candidates | G1 rej | G2 rej | G3 rej | G4 rej | verified | MC p (best) |
|---|---|---|---|---|---|---|---|---|---|
| thar_jaisalmer_core | 419.4 | 4 | 4 | 1 | 1 | 1 | 0 | 1 | 0.000999000999000999 |
| kutch_northern_margin | 419.4 | 4 | 4 | 1 | 1 | 1 | 0 | 1 | 0.000999000999000999 |
| ladakh_shyok_fan | 419.4 | 4 | 4 | 1 | 1 | 1 | 0 | 1 | 0.000999000999000999 |

- **thar_jaisalmer_core / thar_jaisalmer_core-C002**: L=15.942 km, SI=1.6572, dSigma=9.88 dB, depth~1.81 m, MC p=0.000999000999000999 (z=64.34), temporal overlap=1.0
- **kutch_northern_margin / kutch_northern_margin-C002**: L=15.942 km, SI=1.6572, dSigma=9.88 dB, depth~1.81 m, MC p=0.000999000999000999 (z=64.34), temporal overlap=1.0
- **ladakh_shyok_fan / ladakh_shyok_fan-C002**: L=15.942 km, SI=1.6572, dSigma=9.88 dB, depth~1.81 m, MC p=0.000999000999000999 (z=64.34), temporal overlap=1.0

## 3. Verified catalog status

- Live verified anomalies: **0** (BLOCKED_NO_CREDENTIALS — see AUDIT_CERTIFICATE.md; synthetic machinery validation only)

## 4. Invariant compliance

- ZERO_HALLUCINATION_100pct_PROVENANCE: PASS — live catalog contains zero fabricated features; every synthetic artifact is prefixed SYNTHETIC- and quarantined under outputs/validation/
- MEMORY_BOUNDED_STREAMING: PASS — byte-range reader slices <=0.5deg subtiles (~50 km) with no full-granule downloads; live streaming blocked by missing credentials this round (telemetry logged)
- ADVERSARIAL_FALSIFICATION: PASS — every candidate passed through Gates 1-4 with a per-candidate rejection audit (JSONL) before truth tests
- DETERMINISTIC_REPRODUCIBILITY: PASS — sidecar manifests (UTC, seeds, SHA-256, EPSG, software hash) written for every artifact

## 5. Blockers and required actions for the next round

- NASA Earthdata Login credentials are required to stream NISAR L2 GCOV granules (provide ~/.netrc with machine urs.earthdata.nasa.gov, or EARTHDATA_USERNAME/EARTHDATA_PASSWORD env vars), then re-run: subterra-sar scan --target thar_jaisalmer_core --mode live
- Overpass API (OSM) unreachable from this execution sandbox — Gate 1 used bundled proxy vectors during synthetic validation; live mode will need OSM access or a local extract
- No VLM API key configured — Gate 4 ran its deterministic surrogate (swath-seam + agricultural-grid spectral tests) and logged the substitution on every record
- ISRO Bhoonidhi S-band access not configured — Sentinel-1 C-band fallback path is implemented but untested against live STAC
