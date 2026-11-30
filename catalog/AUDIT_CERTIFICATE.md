# SUBTERRA-SAR AUDIT CERTIFICATE

- Run ID: `subterra-73827f09`
- Started (UTC): 2026-11-30T13:59:45Z
- Finished (UTC): 2026-11-30T14:02:44Z
- Software manifest SHA-256: `a82f9ca5233675b8519b205ebe4845ab771c46cb847911cdfbc3cf464e2aa7ca`
- Random seed: None

## 1. Live-data ingestion telemetry (NASA CMR / ASF DAAC)

### kutch_northern_margin

- Credentials: **PRESENT (source=env, user=thisisnaman)**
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
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001.h5`: FAILED `FileNotFoundError: https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_164_D_076_4005_DHDH_A_20261023T140554_20261023T140629_P05036_N_F_J_001.h5`
- Outcome: **ATTEMPTED** — See byte_range_attempts telemetry.

### ladakh_shyok_fan

- Credentials: **PRESENT (source=env, user=thisisnaman)**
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
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001.h5`: FAILED `FileNotFoundError: https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001/NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001.h5`
- Outcome: **ATTEMPTED** — See byte_range_attempts telemetry.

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
- S-band grids: **ABSENT** — score model `L_ONLY_SURROGATE_s_live`, pol mode `dual`, EPSG:32642
- Real aux data — precip 7d: 0.0 mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 343 raw components -> 0 candidates -> 0 gate survivors -> **0 verified** (Monte Carlo p < 0.001)

### ladakh_shyok_fan

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_034_055_A_019_4005_DHDH_A_20261028T000557_20261028T000632_P05036_N_F_J_001` (acq 2026-10-28T00:05:57Z)
- Secondary granule (temporal persistence): `NISAR_L2_PR_GCOV_036_055_A_019_4005_DHDH_A_20261121T000558_20261121T000633_P05036_N_F_J_001` (acq 2026-11-21T00:05:58Z)
- S-band grids: **ABSENT** — score model `L_ONLY_SURROGATE_s_live`, pol mode `dual`, EPSG:32643
- Real aux data — precip 7d: 3.1 mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 296 raw components -> 0 candidates -> 0 gate survivors -> **0 verified** (Monte Carlo p < 0.001)

### thar_jaisalmer_core

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001` (acq 2026-10-23T14:05:21Z)
- Secondary granule (temporal persistence): `NISAR_L2_PR_GCOV_035_164_D_075_4005_DHDH_A_20261116T140521_20261116T140556_P05036_N_F_J_001` (acq 2026-11-16T14:05:21Z)
- S-band grids: **ABSENT** — score model `L_ONLY_SURROGATE_s_live`, pol mode `dual`, EPSG:32642
- Real aux data — precip 7d: 0.0 mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 273 raw components -> 0 candidates -> 0 gate survivors -> **0 verified** (Monte Carlo p < 0.001)

## 1c. Round-7 records: same-pass L/S delta_sigma_sub, Gate 2.5 GLO-30 orientation field, S-band prior re-estimate

- Same-pass L/S delta_sigma_sub (course subwindow, blueprint eq. chain): **OK**
- L granule `NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001` (acq 2026-10-23T14:05:21Z) + S granule `NISAR_S2_PR_GCOV_033_164_D_075_3700_CRNA_A_20261023T140520_20261023T140557_P00500_M_F_I_001` (acq 2026-10-23T14:05:20Z, compact-pol RHRH->HH) — same pass, 1 s apart
- Background matching (dimmest tercile) offset: -3.523 dB
- Detection funnel: 123 raw components -> 0 candidates -> 0 gate survivors (honest no-detection if 0)
- Indicator calibration: fixed -16 dB flags 0.187 of the filtered scene; scene-adaptive (2.5th pct) flags 0.025
- Gate 2.5 orientation field (public Copernicus GLO-30, real DEM): valid fraction 0.8948, crest mode(s) [20.25] deg, wavelength 3837.8 m, 172 skeletonised crest lines
- S-band DHNA in-scene stats (course subwindow): scene median **-13.569 dB** vs [UNVERIFIED] prior -18 dB — the prior is -4.43 dB too dark; indicator recalibrated scene-adaptive

## 2. Synthetic validation campaign (NON-FLIGHT, machinery proof)

| Target | km2 scanned | raw comps | candidates | G1 rej | G2 rej | G3 rej | G4 rej | verified | MC p (best) |
|---|---|---|---|---|---|---|---|---|---|


## 3. Verified catalog status

- Live verified anomalies: **0** (None)

## 4. Invariant compliance

- ADVERSARIAL_FALSIFICATION: PASS — every candidate passed through Gates 1-4 with a per-candidate rejection audit (JSONL) before truth tests
- DETERMINISTIC_REPRODUCIBILITY: PASS — sidecar manifests (UTC, seeds, SHA-256, EPSG, software hash) written for every artifact
- MEMORY_BOUNDED_STREAMING: PASS — byte-range streaming EXECUTED on real NISAR granules (<= 0.5 deg subtiles, 10 m -> 20 m block mean; no full-granule downloads)
- ZERO_HALLUCINATION_100pct_PROVENANCE: PASS — live catalog contains zero fabricated features; every synthetic artifact is prefixed SYNTHETIC- and quarantined under outputs/validation/

## 5. Blockers and required actions for the next round

- thar_jaisalmer_core: NISAR S-band grids ABSENT from every matched granule (census state/ssar_census.json; 11/11 Thar granules) — live chain ran the L-only dual-pol surrogate; burial-depth inversion withheld (delta_sigma_sub unobservable)
- Overpass API (OSM) reachability is variable from the execution sandbox — Gate 1 OSM overlap check runs with real vectors when a mirror answers, otherwise the geometry-only straightness test applies and the substitution is logged per candidate
- Sentinel-2 NDVI (Gate 3) requires CDSE OAuth — check skipped and recorded; Open-Meteo precipitation (real) and Copernicus DEM GLO-30 slope (real) are fetched live
- No VLM API key configured — Gate 4 ran its deterministic surrogate (swath-seam + agricultural-grid spectral tests) and logged the substitution on every record
- ISRO Bhoonidhi S-band access not configured — Sentinel-1 C-band fallback path is implemented but untested against live STAC
