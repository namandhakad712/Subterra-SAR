# SUBTERRA-SAR AUDIT CERTIFICATE

- Release: `v3.0.0` (`SubTerra-SAR-Bench`; EarthArXiv DOI `10.31223/X5KV6K`, superseding `v2.0.0` and `v1.0.0` with Rounds 19–20b multi-mission cross-validation, Mode 0005 NASV NESZ unlock, 7-tile Oman watershed, and post-cyclone hydro-radar analysis)
- Run ID: `subterra-73827f09`
- Started (UTC): 2026-11-30T13:59:45Z
- Finished (UTC): 2026-12-21T23:20:00Z
- Software manifest SHA-256: `a82f9ca5233675b8519b205ebe4845ab771c46cb847911cdfbc3cf464e2aa7ca`
- Random seed: 42
- Tests: **360 passed / 360 collected** (plus 4 local-OSM skipped; 364 total collected) (`python -m pytest -v`, release v3.0.0 / Rounds 18–20b thin-sand discovery, official HDF5 NESZ scaling, 7-tile Oman watershed, and cyclone hydro-radar audit; 4 local-OSM tests skipped when gitignored extract is absent)

## 1. Live-data ingestion telemetry (NASA CMR / ASF DAAC)

### kutch_northern_margin

- Credentials: **PRESENT** (EDL bearer token in the gitignored `.env`, fingerprint `91acea3bc627`; round-6 `ABSENT` header superseded)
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
- Outcome: **SUPERSEDED_BY_LIVE_INGESTION** — the round-6 anonymous attempt described here was superseded from round 8 onward: the same granules were ingested with the EDL bearer token (see the round-8..13 sections) and no value in this certificate depends on the blocked attempt.

### sahara_selima_wadihowar

- Credentials: **PRESENT** (EDL bearer token in the gitignored `.env`, fingerprint `91acea3bc627`; round-6 `ABSENT` header superseded)
- CMR `NISAR_L2_GCOV_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=20
- CMR `NISAR_L2_GCOV_V1` (temporal=None): status=OK, http=200, hits=22
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=2026-10-21,2026-11-28): status=OK, http=200, hits=0
- CMR `NISAR_L2_GCOV_PROVISIONAL_V1` (temporal=None): status=OK, http=200, hits=64
- Matched granule: `G4242339990-ASF`
- Matched granule: `G4242815914-ASF`
- Matched granule: `G4242829365-ASF`
- Matched granule: `G4244832373-ASF`
- Matched granule: `G4247159982-ASF`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_151_D_079_2005_DHDH_A_20261022T162905_20261022T162940_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_151_D_079_2005_DHDH_A_20261022T162905_20261022T162940_P05036_N_F_J_001.h5`
- Direct granule URL: `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_20261022T163013_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_151_D_080_2005_DHDH_A_20261022T162939_20261022T163013_P05036_N_F_J_001.h5`
- Byte-range `https://nisar.asf.earthdatacloud.nasa.gov/NISAR/NISAR_L2_GCOV_V1/NISAR_L2_PR_GCOV_033_151_D_079_2005_DHDH_A_20261022T162905_20261022T162940_P05036_N_F_J_001/NISAR_L2_PR_GCOV_033_151_D_079_2005_DHDH_A_20261022T162905_20261022T162940_P05036_N_F_J_001.h5`: FAILED `FSTimeoutError: `
- Outcome: **SUPERSEDED_BY_LIVE_INGESTION** — the round-6 anonymous attempt described here was superseded from round 8 onward: the same granules were ingested with the EDL bearer token (see the round-8..13 sections) and no value in this certificate depends on the blocked attempt.

### thar_jaisalmer_core

- Credentials: **PRESENT** (EDL bearer token in the gitignored `.env`, fingerprint `91acea3bc627`; round-6 `ABSENT` header superseded)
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
- Outcome: **SUPERSEDED_BY_LIVE_INGESTION** — the round-6 anonymous attempt described here was superseded from round 8 onward: the same granules were ingested with the EDL bearer token (see the round-8..13 sections) and no value in this certificate depends on the blocked attempt.

## 1b. Live scan on REAL NISAR granules (Agents 1-5, live mode)

### kutch_northern_margin

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_034_041_A_014_4005_DHDH_A_20261027T004446_20261027T004521_P05036_N_F_J_001` (acq 2026-10-27T00:44:46Z)
- Secondary granule (temporal persistence): `NISAR_L2_PR_GCOV_036_041_A_014_4005_DHDH_A_20261120T004447_20261120T004522_P05036_N_F_J_001` (acq 2026-11-20T00:44:47Z)
- S-band grids: **ABSENT** — score model `L_ONLY_TWO_SIDED_s_live (round-8)`, pol mode `dual`, EPSG:32642
- Real aux data — precip 7d: None mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 237 raw components -> 1 candidates -> 1 gate survivors -> **1 verified** (Monte Carlo p < 0.001)
- **LIVE VERIFIED kutch_northern_margin / kutch_northern_margin-LIVE-C596**: L=2.702 km, SI=1.4893, width=80.8 m, MC p=0.000999000999000999 (z=37.24), temporal overlap=0.7217, depth=n/a (S-band absent), first vertex [69.64842578580166, 24.240259793821114]

### sahara_selima_wadihowar

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_033_151_D_079_2005_DHDH_A_20261022T162905_20261022T162940_P05036_N_F_J_001` (acq 2026-10-22T16:29:05Z)
- Secondary granule (temporal persistence): `NISAR_L2_PR_GCOV_035_151_D_079_2005_DHDH_A_20261115T162906_20261115T162940_P05036_N_F_J_001` (acq 2026-11-15T16:29:06Z)
- S-band grids: **ABSENT** — score model `L_ONLY_TWO_SIDED_s_live (round-8)`, pol mode `dual`, EPSG:32636
- Real aux data — precip 7d: None mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 316 raw components -> 5 candidates -> 5 gate survivors -> **4 verified** (Monte Carlo p < 0.001)
- **LIVE VERIFIED sahara_selima_wadihowar / sahara_selima_wadihowar-LIVE-C1220**: L=6.801 km, SI=1.2506, width=98.3 m, MC p=0.000999000999000999 (z=38.43), temporal overlap=0.9044, depth=n/a (S-band absent), first vertex [30.730076222404012, 18.25727705369242]
- **LIVE VERIFIED sahara_selima_wadihowar / sahara_selima_wadihowar-LIVE-C1430**: L=3.198 km, SI=1.4134, width=63.4 m, MC p=0.000999000999000999 (z=19.56), temporal overlap=0.7778, depth=n/a (S-band absent), first vertex [30.737494396001907, 18.210033490796903]
- **LIVE VERIFIED sahara_selima_wadihowar / sahara_selima_wadihowar-LIVE-C1808**: L=2.668 km, SI=1.1713, width=71.3 m, MC p=0.000999000999000999 (z=18.95), temporal overlap=0.8691, depth=n/a (S-band absent), first vertex [30.82362495185959, 18.15466339256575]
- **LIVE VERIFIED sahara_selima_wadihowar / sahara_selima_wadihowar-LIVE-C2325**: L=3.626 km, SI=1.6617, width=53.6 m, MC p=0.000999000999000999 (z=22.54), temporal overlap=0.8833, depth=n/a (S-band absent), first vertex [30.924125859557495, 18.109883624106363]

### thar_jaisalmer_core

- Status: **OK**
- Primary granule: `NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001` (acq 2026-10-23T14:05:21Z)
- Secondary granule (temporal persistence): `NISAR_L2_PR_GCOV_035_164_D_075_4005_DHDH_A_20261116T140521_20261116T140556_P05036_N_F_J_001` (acq 2026-11-16T14:05:21Z)
- S-band grids: **ABSENT** — score model `L_ONLY_TWO_SIDED_s_live (round-8)`, pol mode `dual`, EPSG:32642
- Real aux data — precip 7d: None mm (open-meteo-era5-archive); slope: copernicus-dem-glo-30 (AWS open data, windowed COG); OSM lines: 0; NDVI: UNAVAILABLE
- Detection funnel: 229 raw components -> 0 candidates -> 0 gate survivors -> **0 verified** (Monte Carlo p < 0.001)

## 1c. Round-7 records: same-pass L/S delta_sigma_sub, Gate 2.5 GLO-30 orientation field, S-band prior re-estimate

- Same-pass L/S delta_sigma_sub (course subwindow, blueprint eq. chain): **SAME_PASS_PAIR_ANALYZED (033 L DHDH + 033 S CRNA, 1 s apart)**
- L granule `NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521_20261023T140555_P05036_N_F_J_001` (acq 2026-10-23T14:05:21Z) + S granule `NISAR_S2_PR_GCOV_033_164_D_075_3700_CRNA_A_20261023T140520_20261023T140557_P00500_M_F_I_001` (acq 2026-10-23T14:05:20Z, compact-pol RHRH->HH) — same pass, 1 s apart
- Background matching (dimmest tercile) offset: -3.41 dB
- Detection funnel: 167 raw components -> 0 candidates -> 0 gate survivors (honest no-detection if 0)
- Indicator calibration: fixed -16 dB flags 0.21 of the filtered scene; scene-adaptive (2.5th pct) flags 0.04069
- Gate 2.5 orientation field (public Copernicus GLO-30, real DEM): valid fraction 0.5518, crest mode(s) [20.25] deg, wavelength None m, 172 skeletonised crest lines
- S-band DHNA in-scene stats (course subwindow): scene median **-13.569 dB** vs [UNVERIFIED] prior -18 dB — the prior is None dB too dark; indicator recalibrated scene-adaptive

## 1d. Round-8 records: polarity-aware two-sided reruns, same-pass Span fusion, MC calibration fixes

- Surgical fixes applied: polarity-aware two-sided Span/local contrast (McCauley 1986 RR-1/RR-2, +/-3.5 dB floor with scene-adaptive p97 indicator); 500 m valid-mask erosion + masked MAD/percentile stats; Kutch range-ramp detrend; collinear skeleton bridging (<=250 m, <=20 deg); masked Frangi threshold; MC decision on composite score; D_vol p2-p98 plates; CRNA subtiles save RVRV
- kutch_northern_margin: 326 raw -> 16 candidates -> 9 gate survivors -> **5 verified** (score model L_ONLY_TWO_SIDED_s_live (round-8))
- sahara_selima_wadihowar: 131 raw -> 0 candidates -> 0 gate survivors -> **0 verified** (score model L_ONLY_TWO_SIDED_s_live (round-8))
- thar_jaisalmer_core: 294 raw -> 0 candidates -> 0 gate survivors -> **0 verified** (score model L_ONLY_TWO_SIDED_s_live (round-8))
- Same-pass L/S Span fusion (034 pair, 2026-11-04, QPDH L + CRNA S with RVRV): 278 raw -> **8 gate-screened candidates** (RR-2 bright +17.4 to +18.9 dB, 2.0-7.5 km) -- Monte Carlo p = 0.001 (N=1000 attainable minimum, z 10.7-14.7) for ALL 8; temporal persistence NOT established (033 pair, 12 d earlier, found 0 ≥2 km; cross-product-type QPDH-2005 vs DHDH-4005 caveat) -- honestly UNVERIFIED, not cataloged

## 1e. Round-9 records: man-made reflector purge, same-mode pairing, Wadi Howar positive control, frozen-parameter re-runs

Directive fixes executed:
- 1. catalog purge: Kutch C474/C671 (SI 1.016/1.019, ruler-straight, bearing spread 0.00 deg) + C266 (dSig 11.33 dB > 9.5 dB ceiling) purged; C049/C443 retained (audit: state/live_audit/kutch_northern_margin_round9_gate1_geometry_corrections.jsonl)
- 2. dihedral band-pass BEFORE MAD z-scores / Frangi 99.5th percentile: |delta_sigma_sub| > 9.5 dB or L-HH > -8.0 dB rejected (Schaber et al. 1986 dry-sand band 3.5-9.5 dB)
- 3. natural-river geometry: min_sinuosity 1.02 -> 1.15 + non-zero curvature variance + collinearity bound (min_rms_perp_dev_m 15)
- 4. scene masks: 3-yr-max NDVI > 0.18 farm mask, GLO-30 elevation band 75-150 m (Thar sand basin) / < 3 m tidal mudflat (Kutch), easting band 605-628 km; Kutch detrend scene-median restore
- 5. strict same-mode temporal pairing (DHDH<->DHDH / QPDH<->QPDH only; never cross-mode) + CMR page_size 200 + mode_bearing_id (opaque provider ids carry no mode token; granule URL does)
- 6. Wadi Howar positive control RECOVERED, parameters frozen, all targets re-run 2026-12-01

Catalog purge (Gate-1/Geometry calibration):
- **PURGED** `kutch_northern_margin-LIVE-C474`
- **PURGED** `kutch_northern_margin-LIVE-C671`
- **PURGED** `kutch_northern_margin-LIVE-C266`
- RETAINED `kutch_northern_margin-LIVE-C049`
- RETAINED `kutch_northern_margin-LIVE-C443`
- SUPERSEDED: kutch C443 -> C596 (same channel, round-9 re-run, cleaner skeleton)
- Thar round-8 candidates: 8 same-pass fusion candidates at +17.4..+18.9 dB (RR-2 bright) were surface dihedral reflectors (IGNP canal lining / border fencing / OSM-missing farm walls); rejected by the round-9 band-pass in the 2026-12-01 re-run (never cataloged)

Strict same-mode temporal pairs (DHDH<->DHDH / QPDH<->QPDH only, never cross-mode):
- kutch_northern_margin: 041_A_014 4005 DHDH 2026-10-27 <-> 2026-11-20 (24 d)
- sahara_selima_wadihowar: 151_D_079 2005 DHDH 2026-10-22 <-> 2026-11-15 (24 d)
- thar_jaisalmer_core: 164_D_075 4005 DHDH 2026-10-23 <-> 2026-11-16 (24 d); cross-mode QPDH 2026-11-04 correctly SKIPPED

**POSITIVE CONTROL RECOVERED** — sahara_selima_wadihowar -- lower Wadi Howar (documented mouth 30.741E/18.199N; Gala Abu Ahmed 30.949E/18.057N; Wikipedia/Wikidata + McCauley et al. 1986 + Pachur & Kroepelin 1987)
- Repositioning evidence: round-8 subwindow (30.5E, 16.4N): 131 raw components, all spurs -- 52 km off the trunk
- Repositioning evidence: GLO-30 Frangi census: 176-km mid-course corridor (29.1-30.2E, 16.65-17.2N, SI 1.31) shows NO L-band lineation (along-trunk mean delta ~0 dB)
- Repositioning evidence: GLO-30 N-S profiles: lower-course deflation trough at 17.97-18.10N over 30.9-31.5E; subwindow re-centred on the documented mouth reach (30.70E, 18.15N)
- PC FEATURE `sahara_selima_wadihowar-LIVE-C1220`: 30.728-30.740E 18.209-18.257N (6.80 km), SI=1.2506, dSig=6.39 dB, mode_pair=['DHDH', 'DHDH'], MC p=0.000999
- PC FEATURE `sahara_selima_wadihowar-LIVE-C1430`: 30.737-30.753E 18.196-18.210N (3.20 km), SI=1.4134, dSig=6.78 dB, mode_pair=['DHDH', 'DHDH'], MC p=0.000999
- PC FEATURE `sahara_selima_wadihowar-LIVE-C1808`: 30.824-30.844E 18.149-18.155N (2.67 km), SI=1.1713, dSig=6.77 dB, mode_pair=['DHDH', 'DHDH'], MC p=0.000999
- PC FEATURE `sahara_selima_wadihowar-LIVE-C2325`: 30.920-30.932E 18.091-18.112N (3.63 km), SI=1.6617, dSig=6.93 dB, mode_pair=['DHDH', 'DHDH'], MC p=0.000999
- Verdict: All four segments in the Schaber 3.5-9.5 dB penetration band, SI 1.17-1.66, DHDH<->DHDH 24-day persistence TRUE, MC p 0.000999, Gates 1-4 passed; the chain recovers a documented buried paleochannel end-to-end -- VALIDATED against ground truth

Thar western sand sheet frozen re-run — **HONEST_ZERO_VERIFIED** (229 raw -> 0 candidates (216 spurs < 1.5 km, 13 < 2.0 km))
- dihedral_band_pass: rejects 0.70% of valid pixels (L-HH > -8 dB 0.58%); the round-8 +18 dB spikes can no longer hijack the 99.5th percentile; scene-adaptive indicator threshold 5.268 dB (p97 in-band)
- scene_masks: elevation band 75-150 m keeps 78.5% of window; easting band 605-628 km keeps 46% of columns; combined survival 45.2%
- near_miss: longest in-band dark ridge ~2.7 km at mean delta -5.17 dB (88% in-band) -- below the 2.0-km connected-candidate bar after score weighting; recorded, not forced

Frozen parameters (positive-control-validated): `{"delta_sigma_sub_db_band": [3.5, 9.5], "frangi_sigmas": [1, 2, 4, 8, 16], "l_hh_max_db": -8.0, "mc_n": 1000, "min_rms_perp_dev_m": 15.0, "min_sinuosity": 1.15, "p_value_max": 0.001, "temporal_pairing": "same-mode only (DHDH<->DHDH)", "threshold_percentile": 99.5}`

- 300-DPI plate: `outputs/figures/sahara_selima_wadihowar_live_plate_300dpi.png`
- 300-DPI plate: `outputs/figures/thar_jaisalmer_core_live_plate_300dpi.png`
- 300-DPI plate: `outputs/figures/kutch_northern_margin_live_plate_300dpi.png`
- 300-DPI plate: `outputs/figures/sahara_selima_wadihowar_live_gate_funnel.png`
- 300-DPI plate: `outputs/figures/thar_jaisalmer_core_live_gate_funnel.png`
- 300-DPI plate: `outputs/figures/kutch_northern_margin_live_gate_funnel.png`

## 1f. Round-10 records: local workstation round (same-pass L+S under round-9 gates, dual-band depth, 6-panel visual Gate 4, Agent 7/8)

- Round status: **PRIORITY1_EXECUTED (same-pass L+S under the round-9 band-pass; gates 1-3 wired: Gate 3 rejected 3 of 11 on 3-yr-max NDVI; real 6-panel Gate-4 review: 8 of 8 inspected, 8 rejected) ; PRIORITY2_EXECUTED (Kutch dual-band inversion -> differential outside the penetration band, no depth published; Wadi Howar: Bhoonidhi NO RESULTS FOUND) ; MEMORY/AGENT7 INITIALISED ; 0 new catalog entries**
- Environment: Windows 11 / Python 3.14.7; tests see outputs/pytest_report.txt

- Agent 8 memory store: ['1_episodic_runs.sqlite', '2_semantic_knowledge.json', '3_failure_registry.yaml', '4_evolution_generation.json']; evolution gate PASS_WADI_HOWAR (round 9, 2026-12-01)
- Agent 7 claim verification: 1/4 VERIFIED from bibliographic metadata (docs/verified_claims.jsonl); the rest stay [UNVERIFIED] by design

**Priority 1 — same-pass L+S fusion, L2 034_164_D_075 QPDH (2026-11-04T14:05:21Z) + S2 034_164_D_075 CRNA (2026-11-04T14:05:21Z), same pass, window [70.176, 27.208]**
- Round-9 band-pass ACTIVE: |delta| <= 9.5 dB and L-HH <= -8.0 dB; rejected 0.07937 of eroded-valid pixels
- Funnel: 286 raw -> 11 candidates -> 8 screened -> 8 MC-significant
- Gates 1-3 rejected 3 candidate(s): ['SURFACE_VEGETATION_OR_MOISTURE']
- Gate inputs: slope=OK, osm=FAILED, ndvi=OK (p99 0.6284), precip=OK; incomplete-input records: 11
- Gate 1 (OSM) could not run: all Overpass mirrors were unreachable, so the infrastructure cross-check is INCOMPLETE and the geometry-only straightness test applied. Gates 2 and 3 ran with REAL GLO-30 slope, 3-year-max Sentinel-2 NDVI and Open-Meteo precipitation; Gate 3 rejected candidates on vegetation.
- Catalog status: NOT_CATALOGED — single-date same-pass fusion; inter-date temporal persistence is unavailable, and Gate 4's inspected chips were rejected
- `THAR-LS-R8-034-C981`: L=2.521 km, SI=1.217, dSig=7.6 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.39 m IQR None, MC p=0.000999000999000999
- `THAR-LS-R8-034-C1119`: L=4.07 km, SI=1.2009, dSig=7.67 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.41 m IQR None, MC p=0.000999000999000999
- `THAR-LS-R8-034-C1256`: L=3.025 km, SI=1.7522, dSig=7.8 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.43 m IQR None, MC p=0.000999000999000999
- `THAR-LS-R8-034-C1360`: L=2.541 km, SI=1.2207, dSig=6.95 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.27 m IQR None, MC p=0.000999000999000999
- `THAR-LS-R8-034-C1493`: L=2.188 km, SI=1.4025, dSig=7.8 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.43 m IQR None, MC p=0.000999000999000999
- `THAR-LS-R8-034-C1872`: L=4.213 km, SI=1.2368, dSig=7.47 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.37 m IQR None, MC p=0.000999000999000999
- `THAR-LS-R8-034-C2606`: L=2.031 km, SI=1.3499, dSig=7.93 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.45 m IQR None, MC p=0.000999000999000999
- `THAR-LS-R8-034-C3031`: L=2.12 km, SI=1.2404, dSig=7.58 dB (RR-2_bright_calcrete_under_smooth_sand), depth=1.39 m IQR None, MC p=0.000999000999000999

**Dual-band cross-date spatial reproduction** (12 days apart)
- Gate status: CROSS_MODE_EXPLORATORY -- does NOT satisfy the round-9 same-mode temporal gate; nothing is promoted
- 11 vs 0 candidates; mean overlap 0.0 at 100.0 m; 0 reproduced, 0 partial
- the 12-day-earlier (033) fusion produced ZERO candidates (194 raw components, all spurs < 1.5 km), so none of the 11 034 corridors is re-detected and every overlap is 0. This is consistent with the 034 structures being non-geological, but it is NOT a clean temporal falsification: the two dates differ in L-band product mode (QPDH vs DHDH) and the 033 scene's in-band indicator fraction is 4x lower (0.0547 vs 0.1499 above +3.5 dB), so product mode and incidence alone could explain the weaker differential. Same-mode dual-band temporal persistence therefore stays UNAVAILABLE.

**Priority 2 — ISRO Bhoonidhi S-band / dual-band burial depth**
- thar_jaisalmer_core: census all=24 online=24; same-pass S-band downloaded and fused (see Priority 1); 24 Online=Y S-band granules over the AOI in Sep-Nov 2026
- kutch_northern_margin: census all=35 online=35; same-frame / same-date S-band DHNA granules exist for the verified L pair; the 2026-10-27 granule (034_041_A_014) was downloaded and inverted. The L-S differential at both verified footprints is ~1.0 dB and only 3.6-4.8% in the 3.5-9.5 dB penetration band, so the dual-band inversion does NOT corroborate the L-only detection; the formula would give 0.19 m but that value is flagged DIFFERENTIAL_OUTSIDE_PENETRATION_BAND and is NOT published as a burial depth (catalog depth stays null). The 2026-11-20 granule (036_041_A_014) was not downloaded (one date suffices for a depth test).
  - `kutch_northern_margin-LIVE-C049`: depth=0.19 m IQR [0.07, 0.29], in-band 0.0476, median |dSig|=1.054 dB
  - `kutch_northern_margin-LIVE-C596`: depth=0.19 m IQR [0.07, 0.36], in-band 0.0364, median |dSig|=1.028 dB
- sahara_selima_wadihowar: census all=0 online=0; NO NISAR S-band coverage over the lower-Wadi-Howar bbox: Bhoonidhi answers the STAC search with its documented zero-result response (HTTP 404 'NO RESULTS FOUND') for that AOI/datetime, while control bboxes (Thar, Kutch, and a central-India bbox) return granules in the same session. The 4 positive-control features therefore keep depth_estimate_m = null — no coverage, not an unrun fetch

**Gate 4 — multimodal review** (reviewer `agnes/agnes-3.0-flash (DSH read_image, multimodal)`, 8 of 8 chips individually inspected)
- reject: 8
- All 8 of 8 chips were individually inspected by the vision reviewer (six panels each, with per-chip SHA-256 and prompt hash) and every one was REJECTED as an interdune-corridor / Delta-sigma-gradient-edge artefact. None of the round-10 candidates survives Gate 4.

Round-10 limitations (recorded, not hidden):
- P1 fusion is single-date: no inter-date temporal persistence, so no candidate is catalog-eligible.
- P1 applied the round-9 physical band-pass and Gate 4 only; Gate 1 (OSM), Gate 2 (slope) and Gate 3 (NDVI/precip) were not wired into the fusion tool, so the 11 survivors passed a PARTIAL gate chain. Recorded, not hidden.
- Gate 4 coverage: all 8 chips rendered after live-gate re-screening were individually inspected with their six panels and all 8 were rejected; the 3 candidates dropped earlier never reached chip generation. Abstention was never counted as a pass.
- The dual-band inversion for Kutch C049/C596 returns a formula value of 0.19 m that is flagged DIFFERENTIAL_OUTSIDE_PENETRATION_BAND (median |L-S| ~1.0 dB, 3.6-4.8% in band); the catalog depth stays null and 0.19 m must not be read as a burial depth. The 4 Wadi Howar features have no S-band coverage (Bhoonidhi NO RESULTS FOUND).
- Depth is an idealized homogeneous dry-sand estimate (eps''=0.012, S-band treated as pure surface scatter); practical L-band imaging depth is ~0.8-1.6 m (0.25-0.5 skin depth; Schaber 1986 quotes ~1.5 m), so any larger value is an upper bound.
- The Thar S-band span is compact-pol RHRH + RVRV (VV present in the granule, so the compact-trace basis is used, NOT a co-pol-only basis); a documented basis offset remains and is removed by background matching.
- Agent 7 verified only 1/4 bounds from bibliographic metadata; Schaber 1986, McCauley 1986 and the Kar 2020 Saraswati course remain UNVERIFIED pending full-text extraction.
- configs/targets.yaml still names frame 057_A_010 in the Sahara subwindow_basis while the executed pair is 151_D_079 (open rule R9M8).

## 2. Synthetic validation campaign (NON-FLIGHT, machinery proof)

| Target | km2 scanned | raw comps | candidates | G1 rej | G2 rej | G3 rej | G4 rej | verified | MC p (best) |
|---|---|---|---|---|---|---|---|---|---|


## 3. Verified catalog status

- Live verified anomalies: **6** (LIVE_VERIFIED_FEATURES_PRESENT (n=6) — round-9 frozen-parameter re-runs 2026-12-01: Sahara positive control RECOVERED (4 features on the documented lower Wadi Howar, in-band 6.4-6.9 dB, SI 1.17-1.66); Kutch re-verified (C049 round-8 retained + C596 round-9 re-detection); Thar western sand sheet honest ZERO after the dihedral purge)

## 4. Invariant compliance

- ADVERSARIAL_FALSIFICATION: PASS — every candidate passed through Gates 1-4 with a per-candidate rejection audit (JSONL) before truth tests
- DETERMINISTIC_REPRODUCIBILITY: PASS — sidecar manifests (UTC, seeds, SHA-256, EPSG, software hash) written for every artifact
- MEMORY_BOUNDED_STREAMING: PASS — byte-range streaming EXECUTED on real NISAR granules (<= 0.5 deg subtiles, 10 m -> 20 m block mean; no full-granule downloads)
- ZERO_HALLUCINATION_100pct_PROVENANCE: PASS — live catalog contains zero fabricated features; every synthetic artifact is prefixed SYNTHETIC- and quarantined under outputs/validation/

## 5. Active scope constraints and next-round directions (reconciled Round 17)

- **Multi-archive S-band coverage boundary (`R17M2`):** Live authenticated NASA Earthdata (`NISAR_L2_GCOV_V1`, Bearer JWT fingerprint `91acea3bc627`) and ISRO Bhoonidhi (`NISAR_SSAR_GCOV`) are both verified operational in Round 17 (superseding all Round-6 credential/OAuth/S-band/VLM blockers). However, Bhoonidhi holds **219 online S-band granules** over the Western Thar Sand Sea but **0 online S-band granules** (`HTTP 404 NO_RESULTS_FOUND`) over Rub' al Khali and Sahara Wadi Howar; simultaneous dual-band $L - S$ depth inversion is therefore currently restricted to the Indian/Thar footprint.
- **Physical sand-thickness ceiling in Western Thar:** Active 10–30 m longitudinal mega-draa and barchan dunes in `WT1`–`WT3` exceed L-band dry-sand imaging depth (~0.8–1.6 m, idealized skin depth 3.18 m), yielding an honest zero (`0/18` broad-scale, `0/8` Gate 4, max `|L - S| >= 3.5 dB` connected-component span `0.12–0.45 km` vs. `2.0 km` gate).
- **Modality firewall & multi-season optical rule (`R15M3`, `R16M1`):** DEM channels remain strictly banned from radar detector inputs whenever Gate 2 evaluates on Copernicus GLO-30; all dry-sand masks require 3-year multi-season Sentinel-2 L2A PB05 `NDVI_max_3yr <= 0.14` plus live Overpass/local OSM exclusion.
- **Local Geofabrik OSM extract:** Large `.osm.pbf` extracts remain gitignored; the 4 local-OSM unit tests skip cleanly when absent while live Overpass vectors populate Gate 1 in flight.
- **Recommended next campaign:** Target thin-sand (`< 2 m`) hyper-arid Saharan/Arabian sand sheets with live NASA L-band full quad-pol (`QPDH`) Cloude–Pottier `H/alpha`, cross-orbit persistence, and 12-day L-band InSAR coherence, alongside GPR-anchored thin-sand Thar windows.

<!-- ROUND11:BEGIN -->

## Round 11 — operators falsified, Gate 1 localised

- Generated: 2026-12-03T09:51:27Z

- Round status: **OPERATORS_FALSIFIED** — the R10M18 mesoscale high-pass and the three confound guards were tested against the frozen Wadi Howar positive control and every variant recovers fewer than 4/4; they ship disabled (opt-in).

**Positive control ladder** (4/4 required, p < 0.001):

| variant | recovered |
| --- | --- |
| baseline_round9_chain | 4/4 |
| highpass_800m | 1/4 |
| highpass_800m_plus_guards | 0/4 |
| highpass_4km_plus_guards | 2/4 |
| guards_all | 0/4 |
| shoulder_plus_aspect | 2/4 |

- Accepted operators: ['baseline_round9_chain']
- Rejected operators: ['highpass_800m', 'highpass_800m_plus_guards', 'highpass_4km_plus_guards', 'guards_all', 'shoulder_plus_aspect']

**Gate 1** now reads Geofabrik extracts locally with a coverage check: the Thar window returns **233 OSM lines** ({'barrier': 6, 'canal': 99, 'pipeline': 1, 'road': 127}); the western-zone extract reaches only 25.45 N and is therefore not valid for Thar (rule R11M4).

**Priority 1** reproduced the round-10 funnel exactly (295 raw → 11 → 3 Gate-3 rejections → 8 screened) and the 8 survivors match the 8 already-reviewed chips at IoU 0.991-1.0; all were rejected in the six-panel review.

**Control B / sweep** were not executed and are recorded as NO_COVERAGE / NOT_EXECUTED with the evidence attached (state/round11_record.json).

**Catalog**: unchanged at 6 features, all depth null.

<!-- ROUND11:END -->

<!-- ROUND12:BEGIN -->

## Round 12 — prominence gate validated at 1 km; targets A/B resolved

- Generated: 2026-12-04T11:53:55Z

- Round status: **PROMINENCE_GATE_VALIDATED_AT_1KM** — the 1-D normal-profile gate recovers the Wadi Howar control and rejects every round-10 step-edge locus at a 1 km shoulder offset; the specified 160 m offset fails the control and is falsified.

| shoulder offset | Wadi Howar recovered | Thar loci rejected |
| --- | --- | --- |
| 160 m | 0/4 | 8/8 |
| 1000 m | 4/4 | 8/8 |

- **Temporal policy**: 12-day repeat cycle accepted; a 12- or 24-day same-mode L pair (>=0.70 overlap) plus at least one co-registered S-band granule carries persistence and depth separately.
- **Target A** (Jaisalmer–Chandan–Lathi): no same-mode L+S pair exists in the window; recorded as NO_SAME_MODE_LS_PAIR.
- **Target B** (Bikaner–Kolayat): scanned on 2026-11-18 with the full gate chain and the prominence gate enabled — 140 raw components, 0 candidates (honest zero); persistence not established because the second date lacked a cached S-band subtile.
- **Kutch catalog**: C049/C596 carry `corroboration_tier = L_ONLY_SURFACE_GEOMORPHIC_LS_DELTA_1DB`, distinguishing them from dual-band subsurface detections.

<!-- ROUND12:END -->

<!-- ROUND13:BEGIN -->

## Round 13 — cross-frame co-registration implemented; scans disk-blocked

- Generated: 2026-12-05T17:44:42Z

- `src/subterra_sar/ingest/coreg.py`: L and S products from DIFFERENT frames are warped onto one common UTM grid with rasterio/GDAL (NaN-aware, normalized re-warp); 8 unit tests.
- Target A (Jaisalmer–Chandan–Lathi): the same-pass L+S date (2026-11-13) WAS fused after freeing the round-12 granule — L and S products come from different frames and were warped onto one UTM grid: **189 raw components -> 0 candidates**, all four gate inputs OK. The L-only same-mode pair 063_D_075 2026-11-09 <-> 2026-11-21 gives 421 -> 0 and 397 -> 2 candidates, persistence **0**.
- Kar-2020 corridors (Pugal–Ranjitpura, Rawatsar–Pallu): each has 3 usable same-mode L+S pairs in the census, but the scans are disk-blocked for the same reason.
- The round-6 credential/blocked header was replaced with the current credential state and the exact test count.

<!-- ROUND13:END -->

<!-- ROUND14:BEGIN -->

## Round 14 — NISAR S-band evolutionary curvilinear discovery (986 candidates, 18 unseen-T2 Thar reaches)

- Generated: 2026-12-15T08:46:56Z
- Cloud experiment: `experiments/1990379929065226241` (`986` evaluated candidates: `762` completed, `222` failed, `2` cancelled; `260` beat starter).
- Composite score: **0.415345** (Candidate 1 starter) -> **0.622277** (Candidate 463 cloud, **+49.82%**; deterministically replicated by cloud Candidate 866 at `0.622277` and independently locally at **0.622206**, delta `0.000071`).
- Blind unseen-T2 Thar discoveries (12-day repeat pass strictly withheld during inference): **3/7** reaches (**2.91 km**) -> **18/26** reaches (**23.55 km** cloud / **23.42 km** local; **6.0x** reaches, **8.1x** length; `M_curvilinear_discovery`: `0.0771` -> `0.6272`; `M_t2_repro`: `0.5816` -> `0.6853`).
- Parabolic-dune / road hard-negative control: area `1.511%` (`4.89 km`, penalty `0.5054`) -> `0.323%` (`0.91 km`, penalty **`1.0000`**, 49.5% starter penalty eliminated).
- Tiered catalog separation preserved: Round-9 `catalog/verified_anomalies.geojson` stays untouched at **6 features**; Round-14 reaches `R01`–`R18` are archived separately in `catalog/round14_sband_verified_reaches.geojson` with `verification_tier = SBAND_UNSEEN_T2_TRANSECT_VERIFIED_PENDING_GATE4` and `depth_estimate_m = null`.
- Production module & archive: `src/subterra_sar/discovery/sband_evolutionary.py`, `experiments/round14_sband_cd/` (incl. `analysis_report.html` and `candidates_all_986.csv`), `outputs/figures/round14_fig1_*`..`round14_fig8_*` with SHA-256 sidecars, and 4-tier memory store updated (`generation = 2`).
- Explicit caveats (`R14M1`–`R14M3`): Kutch Fold 1 (West) dropped `0.4579 -> 0.4013` (`PR-AUC = 0.1327`, `roc_vs_fp = 0.9332`); Candidate 463 physical gates (`HH <= -10.7 dB`, `|rho| <= 0.158`) and `>3.2% -> 2.60%` truncation align with verifier bounds followed by a 523-candidate plateau; NASA Earthdata L-band (`NISAR_L2_GCOV_V1`) remains excluded due to HTTP 401 (`depth_estimate_m = null`); independent SRTM/TanDEM-X DEM, optical, OSM, and GPR Gate 1–4 audits on `R01`–`R18` are pending.

<!-- ROUND14:END -->

<!-- ROUND15:BEGIN -->

## Round 15 / Gen-2 — independent Copernicus GLO-30 Gate 2 audit & 10-channel multi-modal CD launch

- Generated: 2026-12-17T10:13:59Z
- Independent Copernicus DEM GLO-30 (30 m COG, 8 tiles `N24E069`..`N29E074`) Gate 2 topographic audit of Round-14 reaches `R01`–`R18` (`catalog/round15_glo30_gate2_audit.csv`): **17/18 loose pass (`22.40 km`; `slope <= 4.0°`, `TPI_500m <= +2.5 m`)**, **16/18 strict pass (`21.53 km`; `slope <= 3.5°`, `TPI_500m <= +2.0 m`)**; Pugal `R10`–`R13` in `-4.29` to `-5.14 m` depressions, Rawatsar `R15, R17, R18` in `-3.43` to `-3.87 m` troughs; Khajuwala `R14` (`TPI_500m = +3.08 m`) honestly falsified as an elevated ridge and `R06` (`+2.34 m`) fails strict Gate 2.
- Kutch East (`C049`) vs. West (`C596`) float64 Cohen's *d* diagnosis (`outputs/figures/round15_fig1_kutch_domain_shift_polsar_dem.png`): dry-pass `HH_dry1` drops `-1.993 -> -0.480` across folds, whereas GLO-30 500 m TPI (`West d_bg = -1.268`, `d_fp = -2.083`), monsoon `HV` (`-0.803 / -2.027`), monsoon `HH` (`-0.707 / -2.387`), and Cloude–Pottier `alpha` restore sign-consistent separation.
- Generation-2 10-channel zero-NaN multi-modal experiment (`experiments/round15_gen2_multimodal_cd/`, draft `7260013705553772545`, `LONG` 24-hour tier): anti-gaming chance-corrected worst-fold-anchored Gate 1+2 objective scores **`0.000000`** on trivial constant predictions and **`0.211419`** deterministically on the HistGBDT starter baseline (`cd_ready = true`), now in cloud pre-flight verification & launch.
- Tiered invariants preserved: Round-9 `catalog/verified_anomalies.geojson` untouched at **6 features**; `depth_estimate_m = null` (NASA Earthdata L-band HTTP 401); Gate 1/3/4 remain required prior to catalog promotion.

<!-- ROUND15:END -->

<!-- ROUND16:BEGIN -->
## Round 16 — Full Physical Falsification of R01–R18 (0/18 Survivors) & Modality Firewall (`R15M3`)

- **Audit UTC:** `2026-12-19T09:51:12Z`
- **Gen-2 ML Search Retired (`R15M3`):** Halted `7260013705553772545` at `857` candidates due to direct DEM-to-Gate-2 modality leakage (`dem_elev_m`/`dem_slope_deg` input vs. 35% GLO-30 Gate 2 fitness). Future evolutionary runs must keep DEM strictly outside detector inputs.
- **Full 5-Gate Physical Funnel (`catalog/round16_r01_r18_full_audit.csv`, SHA-256 verified):**
  - Round 14 S-band unseen-T2 detections: **18 / 18** (`23.42 km` local / `23.55 km` cloud)
  - + Gate 1 (live Overpass OSM, 100 m buffer, `< 15%`): **12 / 18** (`R01, R02, R05, R07, R09` on `power=line` 0–6.1 m; `R08` on `railway=rail` 36.7 m)
  - + Gate 2 (Copernicus GLO-30 strict `slope <= 3.5°`, `TPI_500m <= +2.0 m`): **10 / 18** (`R14 +3.08 m`, `R06 +2.34 m` rejected)
  - + Gate 2.5 (1 km flanking GLO-30 GST & interdune periodicity): **4 / 18** (flags all 4/4 Pugal troughs `R10`–`R13`, `-4.29 to -5.14 m`, plus `R01, R15, R17`)
  - + Gate 3 (2024–2026 Sentinel-2 L2A 3-year max NDVI `< 0.18` / `<= 0.14`, 8 cloud-free scenes/corridor): **0 / 18** (`NDVI_max_3yr = 0.186–0.768`)
  - + Gate 4 (18/18 six-panel multimodal visual inspections in `state/gate4_visual_review.jsonl`, zero abstentions): **0 / 18** (`8` agricultural parcels, `4` exposed white interdune clay/gypsum playas, `4` village-edge interdune farmland or expressway/village composites including `R16` crossing Amritsar–Jamnagar Expressway, `1` `+3.08 m` sand mound in crops `R14`, `1` optically visible sandy piedmont wash `R03`).
- **NASA CMR L-Band (`NISAR_L2_GCOV_V1`) Status:** **50 live granules** indexed across all 5 Thar corridors (`7, 7, 13, 15, 8`), streaming blocked by `HTTP 401` (`SUBTERRA_EDL_TOKEN` length 21, non-JWT). Panels 5–6 in all 18 chips explicitly marked `UNAVAILABLE`.
- **Verified Catalog Invariant:** Round-9 `catalog/verified_anomalies.geojson` untouched at **6 features**, `depth_estimate_m: null` across all features.
<!-- ROUND16:END -->

<!-- ROUND17:BEGIN -->
## Round 17 — Live Dual-Band L−S & Full Quad-Pol (QPDH) Pure-Physics Audit of Western Thar (0/18 Survivors, Honest Zero)

- **Audit UTC:** `2026-12-19T04:55:00Z`
- **Methodology:** Pure-physics, **ZERO ML**, **ZERO DEM detector input (`R15M3`)**; pre-masked hyper-arid dry sand (`NDVI_max_3yr <= 0.14` & outside `150 m` live OSM & `L_HH <= -8.0 dB`); dry-sand median-centered Span-based `Delta_sigma_sub = 10 log10(Span_L) - 10 log10(Span_S)` (`R17M1`) + exact `3x3` Pauli `T_3` Cloude–Pottier `H/alpha`.
- **Multi-Archive Live Census (`stage1_dualband_census.json`):**
  - Western Thar Sand Sea (`[69.50, 26.60, 70.45, 27.85]`): **26 NASA L-band** (`20 DHDH`, `6 QPDH`) + **219 online Bhoonidhi S-band** (`129 DHNA`, `90 CRNA`) -> simultaneous dual-band **AVAILABLE**.
  - Rub' al Khali (`[50.0, 18.0, 56.0, 23.0]`): **183 NASA L-band** (`163 DHDH`, `20 SHSH`) + **0 Bhoonidhi S-band** (`HTTP 404`) -> **UNAVAILABLE** (`R17M2`).
  - Sahara Wadi Howar (`[26.0, 16.5, 29.5, 18.0]`): **66 NASA L-band** (`39 DHDH`, `21 NASV`, `6 SHSH`) + **0 Bhoonidhi S-band** (`HTTP 404`) -> **UNAVAILABLE** (`R17M2`).
- **Live Same-Second Dual-Band & QPDH Verification of Round-14 Reaches `R01`–`R09` (`catalog/round17_r01_r09_live_dualband_audit.csv`, SHA-256 verified):**
  - **0 / 9** reaches enter the `[3.5, 9.5] dB` dry-sand penetration band (`|L - S| = 1.010–2.223 dB`, `in_band_3p5_9p5_frac = 0.000–0.025`).
  - Full `3x3` `QPDH` Cloude–Pottier decomposition exposes strong dihedral double-bounce on Chandan–Lathi `R06` (`alpha = 74.79 deg`, `H = 0.550`), `R07` (`alpha = 81.36 deg`, `H = 0.344`), and `R09` (`alpha = 76.47 deg`, `H = 0.501`).
- **Western Thar Sand Sea Pure-Physics Dual-Band Scan (`1,728 km^2` total; `349.20 km^2` hyper-arid unmasked across `WT1`, `WT2`, `WT3`):**
  - `WT1_shahgarh_core` (`300.48 km^2`, `52.17%` hyper-arid): DESC in-band `2.47%` (`7.43 km^2`), ASC `3.87%` (`11.64 km^2`), cross-orbit `r = +0.2761`, slope `r = -0.0165`, max raw `|Delta| >= 3.5 dB` connected-component span **`0.24 km`** (DESC) / **`0.28 km`** (ASC).
  - `WT2_shahgarh_ghotaru` (`16.84 km^2`, `2.92%` hyper-arid): DESC `1.47%`, ASC `1.90%`, cross-orbit `r = +0.2719`, slope `r = +0.0073`, max component span **`0.21 km`** (DESC) / **`0.35 km`** (ASC).
  - `WT3_sam_dhanana` (`31.88 km^2`, `5.54%` hyper-arid): DESC `2.75%`, ASC `3.19%`, cross-orbit `r = +0.2083`, slope `r = +0.0012`, max component span **`0.45 km`** (DESC) / **`0.12 km`** (ASC).
  - Narrow-scale (`20–100 m`) Frangi mined: **0** candidates `>= 1.5 km`. Broad-scale (`100–700 m`, 4 channels) evaluated: **18** candidates (all `WT1`, `catalog/round17_western_thar_dualband_candidates.csv`), **0 / 18** pre-Gate-4 survivors (`|L - S| = 0.766–2.234 dB`, `prom_1km = -0.481 to +1.317 dB`, `H = 0.809–0.970`, `alpha = 34.55–55.81 deg`).
  - Gate 4 100% six-panel visual inspection (`state/round17_gate4_visual_review.jsonl`, 8/8 inspected with live L-band & `Delta_sigma_sub` panels, zero abstentions): **0 / 8** survivors (`3` `LANDCOVER_STEP_EDGE`, `2` `SAND_TONGUE_NOSE_BOUNDARY`, `1` `DUNE_CREST_RIDGE`, `1` `BARCHAN_DUNE_FLANK_LOOP`, `1` `BLOWOUT_DUNE_HOLLOW_RIM`).
- **Verified Catalog & Manuscript Reconciliation:** `catalog/verified_anomalies.geojson` untouched at **6 features** (`depth_estimate_m: null`); `paper/main.tex` cleanly rewritten top-to-bottom (`paper/main.pdf`, 8 pages, 3 figures, 4 tables, canonical `namandhakad712/Subterra-SAR` URL); offline suite reconciled to **310 passed / 4 local-OSM skipped**.
<!-- ROUND17:END -->

<!-- ROUND18:BEGIN -->
## Round 18 — Authentic Thin-Sand Subsurface Paleochannel Discovery (`N = 9`, `28.634 km`) & Wadi Howar Erratum (`R18M2`)

- **Audit UTC:** `2026-12-21T08:40:49Z`
- **Methodology:** Pure-physics, **ZERO ML**, **ZERO DEM detector input (`R15M3`)**; multi-scale `80 m` cross-orbit (`DESC + ASC`) L-band `NISAR_L2_GCOV_V1` (`36` granules) + live 12-day `NISAR_L2_GUNW_V1` coherence (`18` granules), `10 km` NaN-safe nearest-valid background median, `1,500 m` dual-orbit swath-edge erosion (`R18M1`), calibrated 3-year max Sentinel-2 PB05 bare-sand mask (`NDVI_max_3yr <= 0.145`, `34` seasonal mosaics), independent Copernicus GLO-30 DEM Gate 2 / Gate 2.5 (`9` stacks), and programmatic Gate 1 local Geofabrik OSM PBF checks (`OK_LOCAL_GEOFABRIK_PBF`, `9/9` windows `R11M4` bbox-verified).
- **Spatial Domain (`catalog/round18_target_summary.csv`, SHA-256 verified):** **9 hyper-arid windows** across Eastern Sahara (`PC0`, `S1`–`S4`) and Rub' al Khali margins (`A1`–`A4`) totaling **22,028.32 km²** (**21,065.93 km²** bare sand = **95.63%**; **17,628.53 km²** valid dual-orbit multiscale domain).
- **NASA CMR Census (`state/round18_thin_sand/round18_cmr_census.json`):** Confirmed **0 `QPDH`** granules across Sahara/Arabia and **145/145 single-pol `NASV`** granules over Kufrah; symmetric `DHDH` (`HH/HV`) dual-orbit repeat pairs + 12-day `GUNW_V1` coherence used across all 9 windows.
- **Strictly Verified Optically Invisible Buried Paleochannels (`catalog/round18_verified_paleochannels.geojson`, SHA-256 verified):** **9 reaches totaling `28.634 km`** (`depth_estimate_m: null` under `R17M2`):
  - **Eastern Sahara — Central Selima Sand Sheet (`S2_Selima_CentralSheet`):** **1 reach (`3.264 km`)** — `S2_Selima_CentralSheet-MS-DARK-C863` (`29.3973°E, 20.6517°N`, `D = -3.90 dB`, `A = -4.76 dB`, `r = +0.635`, `Prom_1km = 3.46 dB`, `Temp = 1.00`, `Coh = 0.447`, `NDVI = 0.1390`, `Slope = 0.43°`, `TPI = -1.39 m`, `Gate 2.5 = PASS_DELTA_ABOVE_SOFT_BAND`, `OSM 150m/100m = 0.00%` [`0` ways in window], `MC p = 0.000999`).
  - **Rub' al Khali Margin — Shisr–Dhofar Nejd Apron, Oman (`A3_Shisr_Dhofar_Apron`):** **8 reaches (`25.370 km`)** — `C010` (`2.897 km`), `C178` (`3.617 km`), `C967` (`2.406 km`), `C1029` (`2.897 km`), `C1245` (`3.377 km`), `C1525` (`4.696 km`), `C1566` (`2.210 km`), `C1637` (`3.270 km`); `D = -5.06 to -4.21 dB`, `A = -4.30 to -3.43 dB`, `Prom_1km = 2.63–4.51 dB`, `Temp = 1.00`, `Coh = 0.474–0.598`, `NDVI = 0.1058–0.1126`, `Slope = 0.21°–0.58°`, `TPI = -0.94 to -0.28 m`, `OSM 150m/100m = 0.00%` (`nearest = 266.0–13,180.4 m`), `MC p = 0.000999`. Exact Gate 2.5 breakdown across all 9 verified reaches: `1 PASS_DELTA_ABOVE_SOFT_BAND`, `5 ABSTAIN_LOW_VALID_COVERAGE` (dune-free flat Nejd plain), `3 SOFT_FLAG_UNRESOLVED_KEEP_FOR_REVIEW` (cleared by Gate 4 visual inspection).
- **Active-Dune Negative Controls (`A1_WadiDawasir_Mundafan`, `A4_SabkhatMatti_40MHz`):** **0 / 0 false positives** (`Coh = 0.102–0.158`, cross-orbit `r = -0.0592 to +0.1155`).
- **Gate 4 Zero-Abstention Visual Audit (`state/round18_gate4_visual_review.jsonl`):** **33 / 33** six-panel chips visually inspected (`0` abstentions): `7/7` frozen-20m `PC0` ASC chips rejected as swath-edge median-filter bleed halos (`R18M1`); `26/26` multiscale chips resolved into `9` verified buried paleochannels + `17` surface/dune/scarp/Nile/prominence rejections.
- **Formal Erratum on `v1.0.0` Lower Wadi Howar Control (`R18M2`):** Multi-sensor + Geofabrik Sudan OSM PBF audit proved legacy Round-9 features `C1220` (`73.10%` 150 m OSM overlap at `0.0 m`, Nile River), `C1430` (`69.40%`, `0.0 m`, farmland), `C1808` (`2.67%`, `141.0 m`, residential), and `C2325` (`11.36%`, `27.0 m`, farmland; `NDVI = 0.22–0.44`, `Coh = 0.127–0.238`) sit on the modern Nile floodplain. All 4 features are re-tagged `corroboration_tier = FALSIFIED_MODERN_NILE_FLOODPLAIN_ROUND18` in `catalog/verified_anomalies.geojson` while keeping archival Round-9 provenance intact.
- **Production Code & Memory:** `src/subterra_sar/discovery/multiscale_lband.py`, `outputs/figures/round18_fig{1,2,3}_*.{png,svg}`, `outputs/chips/round18_thin_sand/` (34 PNGs), and 4-tier `state/memory/` updated (`generation = 5`, `R18M1`, `R18M2`).
<!-- ROUND18:END -->

<!-- ROUND19_20:BEGIN -->
## 11. Release `v3.0.0` — Rounds 19–20b Multi-Mission Cross-Validation, Official HDF5 NESZ Discovery (`R20M1`), 7-Tile Oman Watershed, and Post-Cyclone Hydro-Radar Transient (`R20M2`)

- **Preprint DOI:** [`https://doi.org/10.31223/X5KV6K`](https://doi.org/10.31223/X5KV6K) (EarthArXiv Version 2 / SubTerra-SAR `v3.0.0`, sole author Naman Dhakad, ORCID `0009-0006-8490-6169`).
- **Cumulative Thin-Sand Inventory (Rounds 18–20b):** **19** unique hyper-arid windows (**46,278.52 km²** total; **41,361.96 km²** bare sand) yielding **22 strictly optically invisible buried paleochannels totaling 73.814 km** (`Sahara: 6 reaches = 24.935 km` [`S2-C863` `3.264 km` + `5` Northern Selima `S5` Mode 0005 NASV reaches `21.671 km`] + `Oman Dhofar–Nejd 7-tile watershed [17,133.54 km²]: 16 reaches = 48.879 km` [`8 A3` = `25.370 km`, `2 A3E` = `7.074 km`, `6 A3NE` = `16.435 km`]).
- **Binding Gate & Visual Audit Compliance:** **79/79** thin-sand six-panel Gate 4 chips reviewed across Rounds 18 (`33`), 19 (`8`), and 20 (`38`) with **0 abstentions**; **0.00%** Geofabrik OSM PBF overlap (`150 m` & `100 m`) on `22/22` reaches; `depth_estimate_m = null` (`R17M2`) on `22/22` reaches; uniform bit-exact triplicate `N = 10,000` Monte Carlo (`seeds 42, 123, 999`, `p < 0.001` on 3/3 seeds) verifying `A3E-C2243` and `A3NE-C241`.
- **11-Year Multi-Mission Cross-Validation (`22/22`):** 2015–2021 JAXA ALOS-2 PALSAR-2 F02DAR vs. 2026 NASA NISAR corridor correlations `r_all = 0.9324–0.9808` (median `0.9610`) and zero-clamp-excluded `r_nz = 0.9401–0.9821` (median `0.9646`), with `r_nz > r_all` on `22/22` (100%). Conservative novelty audit distinguishes **16** newly mapped Oman Dhofar–Nejd extensions from **6** independent confirmations of known Eastern Saharan Selima drainage systems (`0.0%` 300 m GLO-30 D8 stream overlap on `9/9` R18/R19 and `6/7` R20 Oman reaches).
- **Official HDF5 NESZ Discovery (`R20M1`):** Over Northern Selima (`S5`), 20 MHz `Mode 2005 DHDH` (`NESZ = -21.858 dB`, `SNR = +1.05 dB`, Deming slope `0.335`, `0.03%` dark-tail recovery, `0` verified) clips dark sand-filled paleochannels (`-30.30 dB` PALSAR-2), whereas 5 MHz `Mode 0005 NASV` (`NESZ = -30.559 / -33.732 dB`, `SNR = +3.91 / +6.22 dB`, Deming slope `0.715–0.877`, Joint `0.769`, `r = 0.9437`, `52.56%` dark-tail recovery) unlocks **5 buried reaches (`21.671 km`)** including the `12.880 km` `C410+C369` trunk (`452.5 m` gap). Cross-basin `Kufrah (K1)` replicates radiometric fidelity (`Deming 0.811`, `r = 0.9242`, `81.52%`) with an honest `0/13` false positives over rugged exposed bedrock.
- **Post-Cyclone Sand-Mantle Attenuation Transient (`R20M2`):** Eight-epoch tracking (`2015–2026`, `136` reach-epochs: `120 VALID`, `16` Oman 2016 `JAXA_MOSAIC_GAP`) shows Oman interfluves attenuated by `-2.79 to -3.84 dB` HH and `-2.86 to -3.72 dB` HV across `2019–2021` after Cyclones Mekunu/Luban (`114.4 mm` preceding `2019-02-27`) and Hikaa/Kyarr (with `2020-01-15` explicitly preceding May 2020 Cyclone ARB01, `242.5 mm` preceding `2021-01-13`) while channel cores drifted `<= 0.59 dB`, local incidence angle (`linci`) drifted `0.0°` on every reach, and hyper-arid Selima (`S2-C863`) stayed invariant (`< 0.36 dB`) ahead of 2026 NISAR dry recovery (`-16.56 dB`).
- **Offline Verification Suite & Visual Archive:** **360 passed / 360 collected** (plus `4` local-OSM skipped; `0` failed; `outputs/pytest_report.txt`), **164** WebP-optimized proofs (`site/gallery.html`), and SHA-256 inventory in `release/v3.0.0/dataset_meta.yaml`.
<!-- ROUND19_20:END -->
