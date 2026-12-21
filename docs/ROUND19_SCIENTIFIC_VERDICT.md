# Round 19 Scientific Verdict: Multi-Mission L-Band Cross-Validation, Conservative Novelty Audit, and Regional Oman Nejd / Selima Watershed Expansion

**Branch:** `round19-watershed-crosssensor` (branched from `origin/main` at `03fa9e3`; `v2.0.0` EarthArXiv submission artifacts on `main` are completely untouched)  
**Author:** Naman Dhakad (SubTerra-SAR)  
**Binding Governance:** `state/memory/3_failure_registry.yaml` (`R15M3`, `R16M1`, `R11M4`, `R17M2`, `R18M1`)  

---

## 1. Executive Summary

Round 19 executes four independent scientific stress-tests and regional expansions building on the frozen Round-18 pure-physics dual-orbit NISAR L-band detector (`v2.0.0`):

1. **11-Year Multi-Mission Cross-Sensor Validation (`10/10` Confirmed, 100%):** Every verified buried paleochannel across Rounds 18 and 19 (`n = 10` reaches, `31.898 km` total: `1` in Central Selima + `9` in Oman Nejd) is independently confirmed in four calibrated JAXA ALOS-2 PALSAR-2 annual 25 m L-band mosaics (`2015, 2017, 2019, 2021`; 22.9 cm L-HH/HV) co-registered onto the exact 80 m UTM NISAR grids. Across all 10 reaches, corridor pixel-wise Pearson correlation between 2015–2021 PALSAR-2 median contrast and 2026 NISAR dual-orbit contrast spans **`r = 0.9324` to `0.9726`** (mean `r = 0.9535`, all `p < 1e-300`; earliest single-epoch 11-year baseline 2015 vs. 2026 `r = 0.9226–0.9638`), with 100% dark-polarity match (`PALSAR-2 C_10km = -6.345` to `-3.816 dB`). Legacy NASA ASF `ALOS_PSR_RTC_HIGH` (2006–2011) CMR availability is audited and disclosed transparently alongside its on-premises HTTP 401 OAuth restriction for Bearer JWT clients.
2. **Zero-Overclaiming Literature Novelty Audit (`9` Newly Mapped Extensions, `1` Independent Confirmation):** Cross-referencing all 10 verified reaches against published Eastern Sahara and Arabian radar paleodrainage landmarks and independent Copernicus GLO-30 D8 drainage classifies **`S2-C863`** (`3.264 km`) conservatively as `INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM` (`30.6%` 300 m overlap with a subtle GLO-30 trough, `0.0 m` nearest D8 stream, `211.4 km` S of Paillou's 2017 Northern Selima PALSAR benchmark [cite: ks_0c2ed126_9]) and all **9 Oman Nejd reaches** (`28.634 km`: 8 `A3` + 1 `A3E`) as `NEWLY_MAPPED_NISAR_EXTENSION` (`0.0%` GLO-30 D8 surface overlap, `4.8–13.7 km` offset from any surface D8 stream, `38.5–81.3 km` NE of Shisr/Ubar, and `>360 km` from previously mapped Arabian radar channels [cite: ks_e7ff986a_1] [cite: ks_11f4d23f_1]).
3. **Full Oman Nejd Five-Tile Watershed Mosaic (`12,212.02 km²` Surveyed; `1` New Verified Reach in `A3E`):** Expanding around the Round-18 `A3` core across four contiguous `0.45° × 0.45°` tiles (`A3N`, `A3S`, `A3E`, `A3W`) verifies one additional dark-polarity buried reach—**`A3E_Shisr_East-MS-DARK-C1275`** (`3.264 km`, `C_joint = -6.07 dB`, `Prom_1km = 4.98 dB`, `Temp = 1.000`, `MC p = 0.0010`, `OSM 150 m = 0.0%`, 11-year PALSAR-2 `r = 0.9726`)—expanding the verified Oman Nejd catalog to **9 buried reaches (`28.634 km`)** and the combined Afro-Arabian catalog to **10 verified reaches (`31.898 km`)**. The five-tile mosaic sharply delineates the physical preservation window of buried thin-sand channels: flat, high-coherence (`γ = 0.62–0.84`) limestone-apron sand sheets (`A3`, `A3E`) bounded by incoherent Rub' al Khali mega-dunes to the north (`A3N`, `relief = 45.92 m`, `γ = 0.435`, `n = 0`) and west (`A3W`, `relief = 64.07 m`, `γ = 0.314`, `n = 0`) and by exposed incised Dhofar limestone escarpments and modern center-pivot agriculture to the south (`A3S`, `631` OSM ways, `n = 0`).
4. **Central Selima Flanking Expansion (`S2W`, `S2E`) & Northern Selima Benchmark (`S5` at `22.55°N, 29.28°E`):** Scanning `16,991.14 km²` total in Round 19 (`14,230.99 km²` bare sand across 7 tiles) yields `0` additional buried channels in `S2W`, `S2E`, and `S5` after 100% Gate 4 visual inspection (`8/8` wide survivors audited, `0` abstentions, `0` blank panels). At `S5` (Paillou 2017 Northern Selima benchmark [cite: ks_0c2ed126_9]), cross-sensor calibration over `n = 321,924` valid 80 m pixels confirms high tile-wide radiometric fidelity (`r_med = 0.8195`, `r_2015 = 0.8101`), while the single pre-Gate-4 survivor (`S5-BRIGHT-C102`) is rigorously rejected at Gate 4 as an exposed surface bedrock outcrop edge.

---

## 2. Task 1 — Multi-Mission L-Band Cross-Validation (2015–2021 PALSAR-2 vs. 2026 NISAR)

### 2.1 Sensor Provenance & Legacy ALOS-1 ASF Access Disclosure
- **Primary Multi-Mission Baseline (11 Years):** Four calibrated annual JAXA ALOS-2 PALSAR-2 F02DAR 25 m L-band mosaics (`2015, 2017, 2019, 2021`; 22.9 cm wavelength, L-HH and L-HV gamma-naught converted via `10·log10(DN²) − 83.0 dB`), reprojected onto the exact 80 m UTM NISAR detector grids and processed with the identical NaN-safe 10 km coarse median background contrast (`R18M1`).
- **Legacy NASA ASF `ALOS_PSR_RTC_HIGH` (2006–2011) Audit:** NASA CMR confirms 14–25 `ALOS_PSR_RTC_HIGH` granules over each of the 9 Oman Nejd reaches (`A3` and `A3E`), and **0** `ALOS_PSR_RTC_HIGH` granules east of `29.371°E` over Central Selima `S2-C863` (1 `ALOS_PALSAR_LEVEL1.5` granule). Direct streaming from on-premises `data.asf.alaska.edu` redirects to Earthdata OAuth HTTP Basic authentication and returns `HTTP 401` to standard Earthdata Bearer JWTs (`SUBTERRA_EDL_TOKEN`), whereas NASA cloud-hosted NISAR ASF granules authenticate cleanly with the Bearer JWT. Rather than fabricating or downgrading validation, Round 19 executes full pixel-level cross-mission verification across all 4 calibrated JAXA ALOS-2 PALSAR-2 epochs (`2015–2021`) while recording exact CMR granule counts and HTTP status per reach in `catalog/round19_alos_nisar_multidecade_validation.csv`.

### 2.2 Per-Reach Cross-Sensor Validation Table (`n = 10`)

| Reach ID   | Origin   |   Length (km) |   NISAR 2026 C_joint (dB) |   PALSAR-2 Med C_10km (dB) | NISAR / PALSAR-2 Prom_1km (dB)   |   r (2015 vs 2026) |   r (Med vs 2026) |   Corridor px (n) |   ALOS-1 RTC CMR (n) | Verdict                             |
|:-----------|:---------|--------------:|--------------------------:|---------------------------:|:---------------------------------|-------------------:|------------------:|------------------:|---------------------:|:------------------------------------|
| S2-C863    | R18      |         3.264 |                    -4.15  |                     -6.102 | 3.46 / 5.89                      |             0.9608 |            0.969  |              2028 |                    0 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C010    | R18      |         2.897 |                    -4.744 |                     -5.06  | 2.63 / 2.10                      |             0.959  |            0.9673 |              1611 |                   14 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C178    | R18      |         3.617 |                    -4.685 |                     -4.58  | 4.51 / 4.38                      |             0.9334 |            0.9324 |              2501 |                   14 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C967    | R18      |         2.406 |                    -3.906 |                     -4.353 | 3.30 / 3.58                      |             0.9416 |            0.9498 |              2167 |                   14 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C1029   | R18      |         2.897 |                    -4.762 |                     -3.816 | 2.74 / 2.79                      |             0.9406 |            0.9413 |              2342 |                   14 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C1245   | R18      |         3.377 |                    -4.232 |                     -4.184 | 3.79 / 3.49                      |             0.9226 |            0.9448 |              2552 |                   23 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C1525   | R18      |         4.696 |                    -4.225 |                     -3.897 | 2.79 / 2.76                      |             0.948  |            0.9543 |              3146 |                   25 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C1566   | R18      |         2.21  |                    -4.173 |                     -4.469 | 2.66 / 3.15                      |             0.9423 |            0.9434 |              1908 |                   17 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3-C1637   | R18      |         3.27  |                    -4.025 |                     -4.039 | 3.28 / 3.13                      |             0.9488 |            0.9604 |              2562 |                   16 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |
| A3E-C1275  | R19      |         3.264 |                    -6.07  |                     -6.345 | 4.98 / 6.13                      |             0.9638 |            0.9726 |              2514 |                   21 | CONFIRMED_11YR_STABLE_PALSAR2_NISAR |

**Physical Interpretation:** Every reach exhibits identical dark-polarity backscatter depression (`C_10km = -6.345` to `-3.816 dB` in PALSAR-2; `-6.070` to `-3.906 dB` in NISAR) and low cross-polarized depolarization (`HV − HH = -12.90` to `-9.98 dB`), consistent with smooth, specular sand-filled paleochannel troughs incised beneath thin dry aeolian sand sheets (`< 1.5–2.0 m`, consistent with Eastern Sahara and Arabian L-band penetration benchmarks [cite: ks_8f613ec5_4] [cite: ks_8f613ec5_5] [cite: ks_a82c8ff9_18] [cite: ks_748c1eeb_4]). Corridor spatial correlations of `r = 0.9324–0.9726` across an 11-year span rule out ephemeral moisture, transient aeolian ripples, look-angle artifacts, or single-mission calibration drift.

![Figure 1: Multi-mission L-band stability comparing 2015–2021 JAXA ALOS-2 PALSAR-2 mosaics against 2026 NASA NISAR dual-orbit contrast across all 10 verified buried paleochannels.](../outputs/figures/round19_fig1_alos_vs_nisar_20yr_stability.png)

---

## 3. Task 2 — Conservative Literature Novelty & Prior-Mapping Audit

To enforce strict zero-overclaiming hygiene, every verified reach was cross-referenced against published radar and geomorphic literature (Eastern Sahara SIR-A/B/C & PALSAR benchmarks [cite: ks_0c2ed126_9] [cite: ks_748c1eeb_6] [cite: ks_748c1eeb_3] [cite: ks_0c2ed126_4]; Arabian Peninsula SIR-C, ALOS/PALSAR, TanDEM-X, and Dhofar/Nejd studies [cite: ks_e7ff986a_1] [cite: ks_e7ff986a_15] [cite: ks_11f4d23f_1] [cite: ks_c637dc8b_6] [cite: ks_11f4d23f_9] [cite: ks_fc3cd5d4_1] [cite: ks_fc3cd5d4_6] [cite: ks_64311eaa_6]), global hydrography coverage limits (HydroSHEDS 500 m and Basin90m, which explicitly excludes basins with `>50%` sandy desert cover [cite: ks_9e2497c7_2] [cite: ks_9e2497c7_12]), and independent Copernicus GLO-30 D8 surface drainage (computed strictly post-hoc per `R15M3`).

**Decision Rule:** Any reach inside a regionally mapped paleodrainage province with `glo30_d8_overlap_300m >= 0.25` or `glo30_d8_nearest_stream_m <= 150 m` is conservatively tagged `INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM`. Reaches with zero surface D8 overlap, zero optical visibility in dry Sentinel-2 RGB, and geographic separation outside prior published radar paleochannel maps are tagged `NEWLY_MAPPED_NISAR_EXTENSION`.

| Reach ID   | Origin   |   Length (km) | Nearest Landmark (km)                    |   GLO-30 D8 Overlap 300 m |   Nearest D8 Stream (m) | Novelty Classification                         |
|:-----------|:---------|--------------:|:-----------------------------------------|--------------------------:|------------------------:|:-----------------------------------------------|
| S2-C863    | R18      |         3.264 | Paillou (211.4 km)                       |                     0.306 |                       0 | INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM |
| A3-C010    | R18      |         2.897 | Shisr/Ubar Oasis & Dhofar Nejd (81.3 km) |                     0     |                    6400 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3-C178    | R18      |         3.617 | Shisr/Ubar Oasis & Dhofar Nejd (74.7 km) |                     0     |                    9770 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3-C967    | R18      |         2.406 | Shisr/Ubar Oasis & Dhofar Nejd (51.6 km) |                     0     |                    4803 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3-C1029   | R18      |         2.897 | Shisr/Ubar Oasis & Dhofar Nejd (48.4 km) |                     0     |                    7443 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3-C1245   | R18      |         3.377 | Shisr/Ubar Oasis & Dhofar Nejd (54.2 km) |                     0     |                    8236 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3-C1525   | R18      |         4.696 | Shisr/Ubar Oasis & Dhofar Nejd (40.2 km) |                     0     |                    8881 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3-C1566   | R18      |         2.21  | Shisr/Ubar Oasis & Dhofar Nejd (44.2 km) |                     0     |                   11858 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3-C1637   | R18      |         3.27  | Shisr/Ubar Oasis & Dhofar Nejd (38.5 km) |                     0     |                    7490 | NEWLY_MAPPED_NISAR_EXTENSION                   |
| A3E-C1275  | R19      |         3.264 | Shisr/Ubar Oasis & Dhofar Nejd (77.3 km) |                     0     |                   13698 | NEWLY_MAPPED_NISAR_EXTENSION                   |

- **Eastern Sahara (`S2-C863`, `3.264 km`):** Conservatively tagged **`INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM`**. Although `211.4 km` south of Paillou's (2017) Northern Selima PALSAR figure (`22.55°N, 29.28°E`) [cite: ks_0c2ed126_9], it lies inside the regionally recognized Eastern Sahara / Selima Sand Sheet paleodrainage province [cite: ks_748c1eeb_6] [cite: ks_748c1eeb_3] and coincides with a subtle Copernicus GLO-30 D8 trough (`overlap_300m = 0.306`, `nearest = 0.0 m`, azimuth alignment `9.3°`).
- **Oman Nejd (`9` reaches, `28.634 km`):** Tagged **`NEWLY_MAPPED_NISAR_EXTENSION`**. Located `38.5–81.3 km` northeast of Shisr/Ubar oasis (`18.255°N, 53.649°E`) [cite: ks_64311eaa_6] [cite: ks_64311eaa_8], `362.9–407.5 km` southwest of Al-Hinai & Dabbagh's (1997) Umm As Samim SIR-C study [cite: ks_e7ff986a_15], and `510.6–556.3 km` south-southwest of Wiig et al.'s (2018) Safah/`'Uqdat al-Bakrah` buried channel [cite: ks_11f4d23f_1]. All 9 reaches exhibit `0.000` 300 m overlap with Copernicus GLO-30 D8 streams (`4,803–13,698 m` offset) and are completely invisible in dry 10 m Sentinel-2 RGB imagery.

---

## 4. Task 3 & Task 4 — Seven-Tile Regional Expansion (Oman Nejd & Selima Sand Sheet)

### 4.1 Round-19 Seven-Tile Survey Summary (`16,991.14 km²` Total; `14,230.99 km²` Bare Sand)

| Target ID                  | Role                  |   Area (km²) |   Bare Sand (%) |   GLO-30 2 km Relief (m) |   Cross-Orbit r | 12-d Coh (Desc/Asc)   | PALSAR-2 vs NISAR r   | OSM Ways (R11M4)   | Extracted / G4 Rev / Ver   |
|:---------------------------|:----------------------|-------------:|----------------:|-------------------------:|----------------:|:----------------------|:----------------------|:-------------------|:---------------------------|
| A3N_Shisr_North            | OMAN_EXPANSION        |      2434.97 |           81.25 |                    45.92 |          0.6488 | 0.486 / 0.384         | 0.7487                | 5 (OK)             | 3 / 2 / 0                  |
| A3S_Shisr_South            | OMAN_EXPANSION        |      2447.1  |           77.65 |                     4    |          0.8895 | 0.709 / 0.705         | 0.8329                | 631 (OK)           | 15 / 3 / 0                 |
| A3E_Shisr_East             | OMAN_EXPANSION        |      2454.85 |           86.38 |                     3.78 |          0.9523 | 0.837 / 0.837         | 0.9454                | 28 (OK)            | 2 / 1 / 1                  |
| A3W_Shisr_West             | OMAN_EXPANSION        |      2431.12 |           84.12 |                    64.07 |          0.3491 | 0.332 / 0.296         | 0.4805                | 38 (OK)            | 3 / 1 / 0                  |
| S2E_Selima_East            | SELIMA_EXPANSION      |      2414.52 |           84.13 |                    14.26 |          0.8627 | 0.271 / 0.551         | Not run               | 5 (OK)             | 17 / 0 / 0                 |
| S2W_Selima_West            | SELIMA_EXPANSION      |      2383.16 |           87.93 |                    10.41 |          0.6523 | 0.580 / 0.612         | Not run               | 0 (OK)             | 2 / 0 / 0                  |
| S5_SelimaNorth_Paillou2017 | BENCHMARK_PAILLOU2017 |      2425.42 |           84.95 |                     3.21 |          0.7951 | 0.293 / N/A           | 0.8195                | 0 (OK)             | 3 / 1 / 0                  |

### 4.2 Oman Nejd Five-Tile Watershed Mosaic (`12,212.02 km²`, `9` Verified Reaches, `28.634 km`)

Combining Round-18 `A3` (`2,443.98 km²`, `8` reaches, `25.370 km`) with Round-19 `A3N`, `A3S`, `A3E`, and `A3W` yields a contiguous `12,212.02 km²` five-tile mosaic (`catalog/round19_oman_nejd_watershed.geojson`):

- **New Round-19 Discovery (`A3E_Shisr_East-MS-DARK-C1275`):** Located at `18.66263°N, 54.24306°E` (`3.264 km` long, mean width `173.9 m`, `sinuosity = 1.1581`, `C_joint = -6.07 dB`, `Prom_1km = 4.98 dB`, `Temp = 1.000`, `MC p = 0.0010`, `OSM 150 m = 0.0%`, `NDVI_max_3yr = 0.1046`). Confirmed independently in 2015–2021 PALSAR-2 (`r_med = 0.9726`, `r_2015 = 0.9638`, `C_med = -6.345 dB`, `Prom_1km = 6.135 dB`).
- **Width & Morphometric Distribution (`n = 9` Oman reaches):** Width ranges from `160.0 m` to `190.8 m` (median `173.9 m`, mean `171.8 m`, IQR `164.3–174.3 m`); maximum radar-observed buried graph Strahler order is `1` (radar-observed reaches are disconnected sub-reaches beneath variable sand-sheet thickness).
- **Independent GLO-30 Macro-Hydraulic Connectivity (`R15M3` Evaluator-Only):** Tracing RK2 streamlines down the 2.8 km Gaussian-smoothed regional Copernicus GLO-30 elevation gradient (`3.5 km` confluence tolerance; never fed into the SAR detector) groups the 9 buried reaches into **4 NNE-draining macro-corridors** directed from the Dhofar/Nejd limestone piedmont toward the Rub' al Khali margin (consistent with regional Arabian paleodrainage flow toward Umm As Samim [cite: ks_e7ff986a_15] [cite: ks_fc3cd5d4_1]) and maps **3 inferred macro-hydraulic connectors** explicitly separated from radar-detected geometries:

| upstream_reach_id   | downstream_reach_id   |   flowpath_length_km |   closest_approach_km | note                                                                                                     | radar_status                                         |
|:--------------------|:----------------------|---------------------:|----------------------:|:---------------------------------------------------------------------------------------------------------|:-----------------------------------------------------|
| A3-C178             | A3-C010               |                 6.56 |                  0.04 | Independent 2.8 km smoothed Copernicus GLO-30 regional hydraulic streamline (NOT radar-observed channel) | INFERRED (GLO-30 evaluator only; not radar-detected) |
| A3-C1566            | A3-C1029              |                11.84 |                  0.24 | Independent 2.8 km smoothed Copernicus GLO-30 regional hydraulic streamline (NOT radar-observed channel) | INFERRED (GLO-30 evaluator only; not radar-detected) |
| A3-C1637            | A3-C1525              |                 2.56 |                  0.03 | Independent 2.8 km smoothed Copernicus GLO-30 regional hydraulic streamline (NOT radar-observed channel) | INFERRED (GLO-30 evaluator only; not radar-detected) |

- **Physical Preservation Window:** The five-tile survey explains *why* buried paleochannels survive as coherent dual-orbit L-band anomalies strictly within `A3` and `A3E`:
  - **North (`A3N`) & West (`A3W`):** Transition into mobile Rub' al Khali mega-dunes (`2 km relief = 45.92 m` and `64.07 m`), collapsing 12-day L-band coherence (`γ = 0.435` and `0.314`) and cross-orbit correlation (`r = 0.6488` and `0.3491`) while burying bedrock well beyond the ~1.5–2 m L-band skin-depth window [cite: ks_8f613ec5_4] [cite: ks_a82c8ff9_20].
  - **South (`A3S`):** Exposed incised Dhofar limestone plateau escarpments and intense modern center-pivot irrigation (`631` OSM ways), producing exposed surface wadi walls and escarpment edges rejected at Gate 4 (`0` buried reaches).

![Figure 2: Five-tile Oman Nejd buried paleodrainage mosaic, 12-day L-band coherence preservation window, and quantitative geomorphic boundary metrics.](../outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.png)

### 4.3 Selima Sand Sheet Expansion (`S2W`, `S2E`) & Northern Selima Benchmark (`S5`)
- **Central Selima 3-Tile Corridor (`S2W`–`S2`–`S2E`, `7,199.46 km²`):** Both flanking tiles (`S2W`, `2,383.16 km²`; `S2E`, `2,414.52 km²`) satisfy strict hyper-aridity (`NDVI p50 = 0.0966` and `0.1167`) and 100% Geofabrik Sudan OSM enclosure, yielding `19` raw candidates (`2` in `S2W`, `17` in `S2E`) of which **`0`** pass pre-Gate-4 physics cutoffs (mostly asymmetric single-orbit bedrock outcrops and high-contrast linear escarpment ridges in `S2E` failing bilateral prominence or cross-orbit sign consistency). Thus `S2-C863` remains the sole verified buried reach across the 3-tile Central Selima strip.
- **Northern Selima Calibration Benchmark (`S5_SelimaNorth_Paillou2017` at `22.55°N, 29.28°E`):** Paired descending `079_D_077_DHDH` (`L-HH`) with ascending `158_A_013_NASV` (`frequencyB/VVVV`) on `EPSG:32636` (Egypt OSM PBF 100% enclosed, `0` ways) and full-swath dry Sentinel-2 RGB (`2025-12-28`). Over `n = 321,924` valid 80 m pixels, 2026 NISAR descending L-HH reproduces the 2015–2021 JAXA PALSAR-2 subsurface drainage fabric at **`r = 0.8195`** (`r_2015 = 0.8101`, PALSAR-2 internal 2015–2021 `r = 0.9446`). The broad, shallow braided channels visible at `22.55°N, 29.28°E` fall below the strict `>= 3.5 dB` / `>= 2.5 dB` bilateral narrow-channel thresholds (which were frozen without retuning to preserve false-positive specificity), while the sole bright survivor (`S5-BRIGHT-C102`) is rejected at Gate 4 as a visible surface bedrock outcrop patch edge.

![Figure 3: Central Selima three-tile corridor and Northern Selima Paillou (2017) cross-sensor calibration between 2015–2021 PALSAR-2 and 2026 NISAR.](../outputs/figures/round19_fig3_selima_benchmark_and_extension.png)

---

## 5. Gate 4 Visual Inspection Audit (`8/8` Reviewed, `0` Abstained, `0` Blank Panels)

Every wide pre-Gate-4 survivor across all 7 Round-19 tiles (`n = 8`) underwent 100% 6-panel visual inspection (`NISAR DESC`, `NISAR ASC`, `Joint Contrast`, `PALSAR-2 2015–2021`, `Dry Sentinel-2 10 m RGB`, `Copernicus GLO-30 Slope/Relief`) with zero abstentions and zero blank panels (`state/round19_gate4_visual_review.jsonl`):

| Candidate ID   | Tile                       | Polarity   |   Length (km) |   C_joint (dB) | Prom 1 km / 2 km (dB)   |   OSM 150 m (%) |   Blank Panels | Gate 4 Verdict                       |
|:---------------|:---------------------------|:-----------|--------------:|---------------:|:------------------------|----------------:|---------------:|:-------------------------------------|
| A3N-C1727      | A3N_Shisr_North            | DARK       |         3.504 |           3.96 | 0.50 / 3.08             |               0 |              0 | REJECT_SAND_APRON_STEP_EDGE          |
| A3N-C140       | A3N_Shisr_North            | BRIGHT     |         3.217 |           4.82 | 1.35 / 3.51             |               0 |              0 | REJECT_INTERDUNE_HARDPAN_CORRIDOR    |
| A3S-C1244      | A3S_Shisr_South            | BRIGHT     |         2.078 |           4.8  | 3.80 / 1.49             |               0 |              0 | REJECT_SURFACE_WADI_NEAR_PIVOT_FARMS |
| A3S-C1578      | A3S_Shisr_South            | BRIGHT     |         4.542 |           6.12 | 1.80 / 3.69             |               0 |              0 | REJECT_EXPOSED_LIMESTONE_ESCARPMENT  |
| A3S-C1617      | A3S_Shisr_South            | BRIGHT     |         4.456 |           5.7  | 3.86 / 2.06             |               0 |              0 | REJECT_EXPOSED_LIMESTONE_ESCARPMENT  |
| A3E-C1275      | A3E_Shisr_East             | DARK       |         3.264 |           6.07 | 4.98 / 4.62             |               0 |              0 | VERIFIED_BURIED_PALEOCHANNEL         |
| A3W-C1554      | A3W_Shisr_West             | BRIGHT     |         2.031 |           4.25 | 1.94 / 3.33             |               0 |              0 | REJECT_LIMESTONE_PLATEAU_SAND_EDGE   |
| S5-C102        | S5_SelimaNorth_Paillou2017 | BRIGHT     |         2.878 |           5.64 | 3.27 / 4.79             |               0 |              0 | REJECT_SURFACE_OUTCROP_PATCH_EDGE    |

---

## 6. Binding Invariants & Provenance Verification

- **`R15M3` (Zero ML / Zero DEM Detector Inputs):** Confirmed. Copernicus GLO-30 DEM and PALSAR-2 mosaics are strictly post-hoc evaluators; zero ML models or topographic derivatives enter candidate extraction.
- **`R16M1` & `R11M4` (Optical Aridity & OSM Enclosure):** Confirmed across all 7 Round-19 tiles (`NDVI_max_3yr <= 0.145`, `osm_r11m4_enclosed = True` for 7/7 tiles using local Geofabrik `gcc-states`, `sudan`, and `egypt` PBF extracts).
- **`R17M2` (No Synthetic Depth Estimation):** Confirmed. `depth_estimate_m` is strictly `null` (`NaN`) across all 45 rows of `catalog/round19_candidates_audit.csv` and all features in `catalog/round19_oman_nejd_watershed.geojson` (0 ISRO S-band granules outside India).
- **`R18M1` (Swath-Border Erosion & NaN-Safe 10 km Median):** Confirmed across all 7 tiles.
- **Zero-Secret Hygiene:** Verified zero Earthdata JWTs or GitHub tokens in tracked files, logs, or manifests.

### Artifact SHA-256 Provenance Registry

| Artifact                                                             |   Size (bytes) | SHA-256 (prefix)      |
|:---------------------------------------------------------------------|---------------:|:----------------------|
| `catalog/round19_alos_nisar_multidecade_validation.csv`              |           5643 | `f473a0baee853272...` |
| `catalog/round19_novelty_audit.csv`                                  |          12810 | `202ac2d48bace9bf...` |
| `catalog/round19_oman_nejd_watershed.geojson`                        |          50856 | `faf255a92250cf00...` |
| `catalog/round19_target_summary.csv`                                 |           6898 | `ffe5694ea2c46023...` |
| `catalog/round19_candidates_audit.csv`                               |          20810 | `9c2a4d752e06e42e...` |
| `state/round19_gate4_visual_review.jsonl`                            |          11262 | `829372b634e02d22...` |
| `outputs/figures/round19_fig1_alos_vs_nisar_20yr_stability.png`      |         904126 | `cbe30313f0ddef2c...` |
| `outputs/figures/round19_fig1_alos_vs_nisar_20yr_stability.svg`      |         371733 | `f55974cc456ecae9...` |
| `outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.png` |        4101177 | `60020bdc890b539c...` |
| `outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.svg` |        4743058 | `c91061f8a6c9fad7...` |
| `outputs/figures/round19_fig3_selima_benchmark_and_extension.png`    |        5045847 | `f86cfa226364beca...` |
| `outputs/figures/round19_fig3_selima_benchmark_and_extension.svg`    |        5941492 | `203ec99fbfae26da...` |

---

## 7. References

- Abdelkareem, M., Al-Arifi, N., Abdalla, F., Mansour, A., & El-Baz, F. (2020). Mapping Paleohydrologic Features in the Arid Areas of Saudi Arabia Using Remote-Sensing Data. *Water*, 12(2), 417. [cite: ks_c637dc8b_6]
- Al-Hinai, K. G., Dabbagh, A. E., Gardner, W. C., Khan, M. A., & Saner, S. (1997). Shuttle Imaging Radar Views of Some Geological Features in the Arabian Peninsula. *GeoArabia*, 2(2), 165–178. [cite: ks_e7ff986a_1] [cite: ks_a82c8ff9_18] [cite: ks_e7ff986a_15]
- Al Saud, M. (2023). Using Radar and Optical Satellite Images to Delineate Paleodrainages in Desert Regions: A Case of Saudi Arabia. [cite: ks_11f4d23f_9]
- Ben-Romdhane, H., et al. (2023). Detecting and Predicting Archaeological Sites Using Remote Sensing and Machine Learning—Application to the Saruq Al-Hadid Site, Dubai, UAE. *Geosciences*, 13(6), 179. [cite: ks_64311eaa_7]
- Bubenzer, O., Embabi, N. S., & Ashour, M. M. (2020). Sand Seas and Dune Fields of Egypt. *Geosciences*, 10(3), 101. [cite: ks_0c2ed126_4] [cite: ks_0c2ed126_11]
- Elmahdy, S., Ali, T., & Mohamed, M. (2021). Regional Mapping of Groundwater Potential in Ar Rub Al Khali, Arabian Peninsula Using the Classification and Regression Trees Model. *Remote Sensing*, 13(12), 2300. [cite: ks_c637dc8b_5] [cite: ks_fc3cd5d4_12]
- Gaber, A., Abdelkareem, M., Abdelsadek, I. S., Koch, M., & El-Baz, F. (2018). Using InSAR Coherence for Investigating the Interplay of Fluvial and Aeolian Features in Arid Lands: Implications for Groundwater Potential in Egypt. *Remote Sensing*, 10(6), 832. [cite: ks_bc3a1603_2]
- Ghouili, S. (2026). Iram aux colonnes (Coran 89:6-8) et Ubar : ʿĀd, gouffre de Shisr, temple de Ramm et cratères de Wabar. [cite: ks_64311eaa_6] [cite: ks_64311eaa_8]
- He, C., et al. (2023). A global dataset of the shape of drainage systems (Basin90m / HydroSHEDS). [cite: ks_9e2497c7_2] [cite: ks_9e2497c7_12]
- Hilbert, Y. H., Parton, A., Morley, M. W., Linnenlucke, L. P., Jacobs, Z., Clark-Balzan, L., Roberts, R. G., Galletti, C. S., Schwenninger, J.-L., & Rose, J. I. (2015). Archaeological Evidence For Indigenous Human Occupation Of Southern Arabia At The Pleistocene/Holocene Transition: The Case Of Al-Hatab In Dhofar Southern Oman. *Paléorient*, 41(2), 31–49. [cite: ks_fc3cd5d4_1]
- Mansour, K., et al. (2022). Validation of ALOS/PALSAR subsurface penetration depth in arid regions based on field ground-penetrating radar measurements. [cite: ks_8f613ec5_4]
- Paillou, P. (2017). Mapping Palaeohydrography in Deserts: Contribution from Space-Borne Imaging Radar. *Water*, 9(3), 194. [cite: ks_0c2ed126_9] [cite: ks_748c1eeb_6]
- Wiig, F., Harrower, M. J., Braun, A., Nathan, S., Lehner, J. W., Simon, K. M., Sturm, J. O., Trusler, A. K., Dumitru, I. A., Hensley, S., & Clark, T. (2018). Mapping a Subsurface Water Channel with X-Band and C-Band Synthetic Aperture Radar at the Iron Age Archaeological Site of ‘Uqdat al-Bakrah (Safah), Oman. *Geosciences*, 8(9), 334. [cite: ks_11f4d23f_1] [cite: ks_748c1eeb_4] [cite: ks_748c1eeb_5]
- Yang, X., et al. (2021). Additional Reference Height Error Analysis for Baseline Calibration Based on a Distributed Target DEM in TwinSAR-L. *Remote Sensing*, 13(14), 2750. [cite: ks_8f613ec5_5]
- Youssef, A. M. (2009). Mapping the mega paleodrainage basin using shuttle radar topography mission in Eastern Sahara and its impact on the new development projects in Southern Egypt. *Geo-spatial Information Science*, 12(3), 182–190. [cite: ks_748c1eeb_3]
- Zerboni, A., Perego, A., Mariani, G. S., Brandolini, F., Al Kindi, M., Regattieri, E., Zanchetta, G., Borgi, F., Charpentier, V., & Cremaschi, M. (2020). Geomorphology of the Jebel Qara and coastal plain of Salalah (Dhofar, southern Sultanate of Oman). *Journal of Maps*, 16(2), 187–198. [cite: ks_fc3cd5d4_6]
