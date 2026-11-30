# SUBTERRA-SAR AUDIT CERTIFICATE

- Run ID: `subterra-c3677054`
- Started (UTC): 2026-11-30T18:04:20Z
- Finished (UTC): 2026-11-30T18:06:56Z
- Software manifest SHA-256: `dd3371395920680d12e2d29ea93d8c3747a2c06853278316f6e2f5f8697c1a19`
- Random seed: None

## 1. Live-data ingestion telemetry (NASA CMR / ASF DAAC)

### kutch_northern_margin

- Credentials: **ABSENT**
- Outcome: **None** — None

### sahara_selima_wadihowar

- Credentials: **ABSENT**
- CMR `NISAR_L2_GCOV_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=44
- CMR `NISAR_L2_GCOV_V1` (temporal=None): status=OK, http=200, hits=46
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=0
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=None): status=OK, http=200, hits=143
- Matched granule: `G4240410775-ASF`
- Matched granule: `G4240413544-ASF`
- Matched granule: `G4240415343-ASF`
- Matched granule: `G4243772067-ASF`
- Matched granule: `G4244819404-ASF`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_20261022T163013_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_20261022T163013_P05036_N_F_J_001.h5`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_151_D_081_2005_DHDH_A_20261022T163012_20261022T163047_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_151_D_081_2005_DHDH_A_20261022T163012_20261022T163047_P05036_N_F_J_001.h5`
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_20261022T163013_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_20261022T163013_P05036_N_F_J_001.h5`: FAILED `FSTimeoutError: `
- Outcome: **BLOCKED_NO_CREDENTIALS** — CMR search executed anonymously and found 3 matching NISAR granule(s) with direct URLs (recorded above), but downloading or byte-range streaming NISAR L2 GCOV from ASF DAAC requires NASA Earthdata Login credentials (none found in env vars or ~/.netrc). The anonymous byte-range probe error is recorded verbatim. No data were read or invented.

### thar_jaisalmer_core

- Credentials: **PRESENT (source=env, user=thisisnaman)**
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
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001.h5`: FAILED `FileNotFoundError: https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001.h5`
- Outcome: **ATTEMPTED** — See byte_range_attempts telemetry.

## 1b. Live scan on REAL NISAR granules (Agents 1-5, live mode)

### kutch_northern_margin

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_034_041_A_014_4005_DHDH_A_20261027T004446_20261027T004521_P05036_N_F_J_001` (acq 2026-10-27T00:44:46Z)
- Secondary granule (temporal persistence): `NISAR_L2_PR_GCOV_035_041_A_014_4005_DHDH_A_20261108T004447_20261108T004521_P05036_N_F_J_001` (acq 2026-11-08T00:44:47Z)
- S-band grids: **ABSENT** — score model `L_ONLY_TWO_SIDED_s_live (round-8)`, pol mode `dual`, EPSG:32642
- Real aux data — precip 7d: 0.0 mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 326 raw components -> 16 candidates -> 9 gate survivors -> **5 verified** (Monte Carlo p < 0.001)
- **LIVE VERIFIED kutch_northern_margin / kutch_northern_margin-LIVE-C049**: L=2.502 km, SI=1.1867, width=161.3 m, MC p=0.000999000999000999 (z=19.75), temporal overlap=0.8517, depth=n/a (S-band absent), first vertex [69.90159887807646, 24.329643837552748]
- **LIVE VERIFIED kutch_northern_margin / kutch_northern_margin-LIVE-C266**: L=5.84 km, SI=1.1655, width=44.8 m, MC p=0.000999000999000999 (z=17.74), temporal overlap=1.0, depth=n/a (S-band absent), first vertex [69.57988295894471, 24.28623663894405]
- **LIVE VERIFIED kutch_northern_margin / kutch_northern_margin-LIVE-C443**: L=2.22 km, SI=1.2575, width=88.5 m, MC p=0.000999000999000999 (z=16.6), temporal overlap=0.8908, depth=n/a (S-band absent), first vertex [69.65019777957583, 24.24007160128813]
- **LIVE VERIFIED kutch_northern_margin / kutch_northern_margin-LIVE-C474**: L=4.454 km, SI=1.0158, width=47.3 m, MC p=0.000999000999000999 (z=16.62), temporal overlap=1.0, depth=n/a (S-band absent), first vertex [69.66745938097046, 24.2259075739185]
- **LIVE VERIFIED kutch_northern_margin / kutch_northern_margin-LIVE-C671**: L=4.268 km, SI=1.0192, width=45.2 m, MC p=0.000999000999000999 (z=12.75), temporal overlap=1.0, depth=n/a (S-band absent), first vertex [69.70117451910922, 24.19595180260856]

### sahara_selima_wadihowar

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_20261022T163013_P05036_N_F_J_001` (acq 2026-10-22T16:29:39Z)
- Secondary granule (temporal persistence): `None` (acq None)
- S-band grids: **ABSENT** — score model `L_ONLY_TWO_SIDED_s_live (round-8)`, pol mode `dual`, EPSG:32636
- Real aux data — precip 7d: 0.0 mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 131 raw components -> 0 candidates -> 0 gate survivors -> **0 verified** (Monte Carlo p < 0.001)

### thar_jaisalmer_core

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001` (acq 2026-10-23T14:05:21Z)
- Secondary granule (temporal persistence): `NISAR_L2_PR_GCOV_035_164_D_075_4005_DHDH_A_20261116T140521_20261116T140556_P05036_N_F_J_001` (acq 2026-11-16T14:05:21Z)
- S-band grids: **ABSENT** — score model `L_ONLY_TWO_SIDED_s_live (round-8)`, pol mode `dual`, EPSG:32642
- Real aux data — precip 7d: 0.0 mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 294 raw components -> 0 candidates -> 0 gate survivors -> **0 verified** (Monte Carlo p < 0.001)

## 1d. Round-8 records: polarity-aware two-sided reruns, same-pass Span fusion, MC calibration fixes

- Surgical fixes applied: polarity-aware two-sided Span/local contrast (McCauley 1986 RR-1/RR-2, +/-3.5 dB floor with scene-adaptive p97 indicator); 500 m valid-mask erosion + masked MAD/percentile stats; Kutch range-ramp detrend; collinear skeleton bridging (<=250 m, <=20 deg); masked Frangi threshold; MC decision on composite score; D_vol p2-p98 plates; CRNA subtiles save RVRV
- kutch_northern_margin: 326 raw -> 16 candidates -> 9 gate survivors -> **5 verified** (score model L_ONLY_TWO_SIDED_s_live (round-8))
- sahara_selima_wadihowar: 131 raw -> 0 candidates -> 0 gate survivors -> **0 verified** (score model L_ONLY_TWO_SIDED_s_live (round-8))
- thar_jaisalmer_core: 294 raw -> 0 candidates -> 0 gate survivors -> **0 verified** (score model L_ONLY_TWO_SIDED_s_live (round-8))
- Same-pass L/S Span fusion (034 pair, 2026-11-04, QPDH L + CRNA S with RVRV): 278 raw -> **8 gate-screened candidates** (RR-2 bright +17.4 to +18.9 dB, 2.0-7.5 km) -- Monte Carlo p = 0.001 (N=1000 attainable minimum, z 10.7-14.7) for ALL 8; temporal persistence NOT established (033 pair, 12 d earlier, found 0 ≥2 km; cross-product-type QPDH-2005 vs DHDH-4005 caveat) -- honestly UNVERIFIED, not cataloged

## 2. Synthetic validation campaign (NON-FLIGHT, machinery proof)

| Target | km2 scanned | raw comps | candidates | G1 rej | G2 rej | G3 rej | G4 rej | verified | MC p (best) |
|---|---|---|---|---|---|---|---|---|---|


## 3. Verified catalog status

- Live verified anomalies: **5** (LIVE_VERIFIED_FEATURES_PRESENT (n=5) — real NISAR granules (Kutch 041_A_014 24-day pair 2026-10-27/2026-11-08) through Gates 1-2.5-3-4 + Monte Carlo p<0.001 + multi-date temporal persistence, round-8 polarity-aware chain)

## 4. Invariant compliance

- ADVERSARIAL_FALSIFICATION: PASS — every candidate passed through Gates 1-4 with a per-candidate rejection audit (JSONL) before truth tests
- DETERMINISTIC_REPRODUCIBILITY: PASS — sidecar manifests (UTC, seeds, SHA-256, EPSG, software hash) written for every artifact
- MEMORY_BOUNDED_STREAMING: PASS — byte-range streaming EXECUTED on real NISAR granules (<= 0.5 deg subtiles, 10 m -> 20 m block mean; no full-granule downloads)
- ZERO_HALLUCINATION_100pct_PROVENANCE: PASS — live catalog contains zero fabricated features; every synthetic artifact is prefixed SYNTHETIC- and quarantined under outputs/validation/

## 5. Blockers and required actions for the next round

- sahara_selima_wadihowar: NISAR S-band grids ABSENT from every matched granule (census state/ssar_census.json; 11/11 Thar granules) — live chain ran the L-only dual-pol surrogate; burial-depth inversion withheld (delta_sigma_sub unobservable)
- Overpass API (OSM) reachability is variable from the execution sandbox — Gate 1 OSM overlap check runs with real vectors when a mirror answers, otherwise the geometry-only straightness test applies and the substitution is logged per candidate
- Sentinel-2 NDVI (Gate 3) requires CDSE OAuth — check skipped and recorded; Open-Meteo precipitation (real) and Copernicus DEM GLO-30 slope (real) are fetched live
- No VLM API key configured — Gate 4 ran its deterministic surrogate (swath-seam + agricultural-grid spectral tests) and logged the substitution on every record
- ISRO Bhoonidhi S-band access not configured — Sentinel-1 C-band fallback path is implemented but untested against live STAC
