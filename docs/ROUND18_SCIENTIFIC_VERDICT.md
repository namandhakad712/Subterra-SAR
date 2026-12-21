# Subterra-SAR Round 18 Scientific Verdict & Audit Report
**Authentic Thin-Sand Subsurface Paleochannel Discovery via Multi-Orbit L-Band NISAR (`GCOV_V1` + `GUNW_V1`)**

---

## 1. Executive Scientific Verdict

Across **9 hyper-arid windows totaling 22,028.32 km²** (**21,065.93 km²** bare sand = **95.63%** with 3-year max Sentinel-2 PB05 `NDVI <= 0.145`; **17,628.53 km²** valid dual-orbit multiscale domain after 1,500 m footprint erosion) spanning the **Eastern Sahara (Selima Sand Sheet & Wadi Howar margins)** and **Rub' al Khali margins (Saudi Arabia, Oman, UAE)**, live dual-orbit NASA **NISAR L-band (24 cm)** streaming (**36 `NISAR_L2_GCOV_V1`** + **18 `NISAR_L2_GUNW_V1`** granules + **34 seasonal Sentinel-2 L2A PB05 mosaics** + **9 Copernicus GLO-30 DEM stacks** + **3 official Geofabrik OpenStreetMap PBF extracts** covering 9/9 windows under rule `R11M4`) establishes four rigorous scientific conclusions:

1. **Nine Strictly Verified, Optically Invisible Buried Paleochannels (28.634 km total length; 9/9 = 0.00% OSM Overlap):**
   A strictly pure-physics (zero ML, zero DEM detector input, `R15M3`-compliant) **multi-scale cross-orbit L-band detector** (`80 m` multi-looked `HH/HV`, `10 km` NaN-safe background median, `1,500 m` dual-orbit swath-edge erosion) audited by **100% programmatic Gate 1 Geofabrik OSM PBF checks (`150 m` and `100 m` UTM buffers)** and **100% 6-panel Gate 4 visual inspection (`33/33` chips reviewed, zero abstentions)** verified **9 authentic, optically invisible subsurface paleochannels**:
   - **1 reach in the Eastern Sahara Central Selima Sand Sheet** (`S2_Selima_CentralSheet-MS-DARK-C863`, `3.264 km`, `29.3973°E, 20.6517°N`), cutting orthogonally (`~70°`, East–West) beneath continuous NNE–SSW wind-blown sand streaks (`D = -3.90 dB`, `A = -4.76 dB`, `r = +0.635`, `Prom_1km = 3.46 dB`, `Temp = 1.00/1.00`, `Coh = 0.447`, `slp = 0.43°`, `TPI = -1.39 m`, `NDVI = 0.1390`, `Gate 2.5 = PASS_DELTA_ABOVE_SOFT_BAND`, `OSM 150m/100m = 0.00%` with `0` mapped ways in the entire 50 km window, `MC p = 0.000999`).
   - **8 reaches across the Shisr–Dhofar Nejd Apron, Oman** (`A3_Shisr_Dhofar_Apron-MS-DARK-C010`, `C178`, `C967`, `C1029`, `C1245`, `C1525`, `C1566`, `C1637`; `25.370 km` total, `2.210–4.696 km` each), mapping a dendritic sand-filled buried paleodrainage network beneath the dead-flat Nejd limestone–silt plain (`D = -5.06 to -4.21 dB`, `A = -4.30 to -3.43 dB`, `r = +0.519 to +0.917`, `Prom_1km = 2.63–4.51 dB`, `Temp = 1.00/1.00`, `Coh = 0.474–0.598`, `slp = 0.21°–0.58°`, `TPI = -0.94 to -0.28 m`, `NDVI = 0.1058–0.1126`, `OSM 150m/100m = 0.00%` on 8/8 reaches with nearest mapped feature `266.0 m–13,180.4 m` away, `MC p = 0.000999`).
2. **Three-Axis Pure-Physics Signature Separating Buried Radar Rivers from All Desert False Positives:**
   Every single one of the **9 verified buried paleochannels (`9/9`, `100%`)** occupies an isolated physical domain in `(Signed Cross-Orbit L-HH Contrast, 12-Day GUNW Coherence, Independent GLO-30 Relief)`:
   - **Verified buried paleochannels (`n = 9`):** Dark specular smooth-sand fill (`Δσ = -5.06 to -3.43 dB` in both DESC & ASC), intermediate 12-day coherence (`Coh = 0.447–0.598` contrasting against coherent `0.68–0.85` basement flanks), dead-flat surface topography (`slope = 0.21°–0.58°`, `TPI = -1.39 to -0.28 m`), and `0.00%` OSM infrastructure overlap.
   - **Active mobile dune fields (`A1`, `A4` negative controls + `A2-C297/C437`):** Severe 12-day InSAR decorrelation (`Coh = 0.102–0.158`), near-zero cross-orbit scene correlation (`r = -0.0592 to +0.1155`), and **0/0 false positives** in `A1` and `A4`.
   - **Exposed bedrock scarps, yardangs, modern braided wadis, and Nile/farm infrastructure (`BRIGHT` candidates across `PC0`, `S4`, `A3`):** Positive L-HH backscatter (`+3.8 to +6.3 dB`) and high coherence (`0.688–0.915`) — **100% eliminated** by Gate 1 OSM (`PC0-C838`: `96.08%`, `PC0-C1140`: `84.01%`, `A3-C1849`: `43.32%`) and Gate 4 visual inspection.
   - **Visible incised sand-filled wadis & escarpment lee-dune aprons (`S2-C969/C997`, `S4-C1251`, `PC0-C325`):** Dark L-HH contrast (`-4.0 to -5.0 dB`) but strongly depressed GLO-30 topography (`TPI = -4.87 to -3.01 m`) and visibly bounded by exposed rock plateaus/scarps in Sentinel-2 RGB.
3. **Formal Erratum & Falsification of `v1.0.0` Lower Wadi Howar Positive-Control Catalog (`C1220`, `C1430`, `C1808`, `C2325` — Rule `R18M2`):**
   Multi-sensor + local Geofabrik OSM PBF audit (`r18_PC0_WadiHowar_Lower.json`, `round18_osm_gate1_pbf_results.json`, `PC0_catalog_v1_audit_overview.png`) proved that all 4 legacy Round-9 reaches in lower Wadi Howar sit on the **modern Nile River channel and irrigated floodplain**:
   - `sahara_selima_wadihowar-LIVE-C1220`: **`73.10%`** 150 m OSM overlap at `0.0 m` (`waterway=river (نهر النيل)`), `NDVI_max_3yr = 0.22–0.44`, 12-day coherence `0.127–0.238`.
   - `sahara_selima_wadihowar-LIVE-C1430`: **`69.40%`** 150 m OSM overlap at `0.0 m` (`landuse=farmland`).
   - `sahara_selima_wadihowar-LIVE-C1808`: **`2.67%`** 150 m OSM overlap at `141.0 m` (`highway=residential`) on the Nile floodplain margin.
   - `sahara_selima_wadihowar-LIVE-C2325`: **`11.36%`** 150 m OSM overlap at `27.0 m` (`landuse=farmland`) inside irrigated Nile parcels.
   These 4 features are formally re-tagged with `corroboration_tier = FALSIFIED_MODERN_NILE_FLOODPLAIN_ROUND18` in `catalog/verified_anomalies.geojson` while preserving archival Round-9 provenance fields, and Round 18 delivers its strictly verified buried paleochannel catalog independently in `catalog/round18_verified_paleochannels.geojson`.
4. **Two New Failure-Registry Modes Documented (`R18M1`, `R18M2`):**
   - **`R18M1` (Swath-edge median-filter bleed & detector spatial-scale mismatch):** `500 m` swath erosion (`R6M7`) is narrower than the `1,250 m` radius of a `2.5 km` background median filter, generating `~1 km`-wide single-orbit halos along `PC0` ascending track `158_A_011` (`7/7` frozen-20m ASC chips rejected). Meanwhile, the frozen Round-9 `20 m` / `2.5 km` median pipeline yielded **0/9** pre-Gate-4 survivors across all thin-sand aprons because `0.3–3.0 km`-wide buried radar rivers were high-pass-filtered into flat interiors. Resolved via `1,500 m` dual-orbit footprint erosion + NaN-safe `10 km` median + `80 m` multi-scale polarity-separated cross-orbit consensus.
   - **`R18M2` (`v1.0.0` Lower Wadi Howar positive-control falsification):** When Gate 1 OSM (`0 lines`) and Gate 3 NDVI (`UNAVAILABLE`) were both blind in Round 9, the L-only detector locked onto the modern Nile River channel and irrigated floodplain at `30.73°–30.92°E, 18.11°–18.26°N` rather than the dry sand-buried paleochannel further west.

---

## 2. NASA CMR Availability & Target Window Summary (9/9 Windows)

Live NASA CMR inventory (`round18_cmr_census.json`) confirmed **0 `QPDH` (quad-pol) granules** across the Eastern Sahara and Rub' al Khali, and **145/145 single-pol (`NASV`)** granules over the Kufrah Basin (deprioritized accordingly). All 9 selected targets have symmetric dual-orbit (`DESC + ASC`) dual-pol `DHDH` (`HH`, `HV`) `NISAR_L2_GCOV_V1` repeat pairs (`12–24 d`), live `NISAR_L2_GUNW_V1` 12-day interferometric coherence pairs, and `R11M4` bbox-verified local Geofabrik OSM PBF coverage (`status = OK_LOCAL_GEOFABRIK_PBF` on 9/9 windows).

| target_id | area (km²) | bare_sand (km²) | bare_sand (%) | ndvi_p50 | relief_2km (m) | cross_r (20 m) | temp_r_desc | coh_mean | OSM ways (PBF) | ms_pre_g4_1km | ms_pre_g4_2km | g4_verified |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PC0_WadiHowar_Lower | 2797.87 | 2269.44 | 81.11 | 0.1251 | 8.01 | 0.5772 | 0.7430 | 0.512 | 4986 | 3 | 4 | 0 |
| S1_BirSafsaf_RadarRiver | 2419.72 | 2129.72 | 88.02 | 0.1116 | 8.44 | 0.6365 | 0.6347 | 0.461 | 96 | 0 | 0 | 0 |
| S2_Selima_CentralSheet | 2401.78 | 2375.69 | 98.91 | 0.1086 | 10.44 | 0.6338 | 0.7048 | 0.523 | 0 | 2 | 3 | **1** |
| S3_WadiHowar_MidLower_West | 2442.18 | 2429.19 | 99.47 | 0.1143 | 6.64 | 0.6903 | 0.7756 | 0.419 | 1 | 0 | 0 | 0 |
| S4_Nukheila_SelimaSouth | 2370.15 | 2369.31 | 99.96 | 0.1075 | 13.11 | 0.6931 | 0.8246 | 0.569 | 2 | 2 | 2 | 0 |
| A1_WadiDawasir_Mundafan | 2434.05 | 2434.05 | 100.00 | 0.0940 | 32.24 | 0.1155 | 0.5595 | 0.158 | 1 | 0 | 0 | 0 |
| A2_WadiSahba_YabrinApron | 2358.86 | 2308.63 | 97.87 | 0.0814 | 6.18 | 0.6711 | 0.7664 | 0.419 | 97 | 1 | 3 | 0 |
| A3_Shisr_Dhofar_Apron | 2443.98 | 2441.75 | 99.91 | 0.1121 | 22.26 | 0.6540 | 0.8454 | 0.622 | 77 | 10 | 14 | **8** |
| A4_SabkhatMatti_40MHz | 2359.73 | 2308.15 | 97.81 | 0.1075 | 17.39 | -0.0592 | 0.5534 | 0.102 | 67 | 0 | 0 | 0 |
| **TOTAL / MEAN** | **22028.32** | **21065.93** | **95.63** | — | — | — | — | — | **5327** | **18** | **26** | **9** |

---

## 3. Strictly Verified Round-18 Buried Paleochannels (`N = 9`, `28.634 km`)

All 9 verified reaches pass every binding failure-registry invariant: `length >= 2.0 km`, `sinuosity >= 1.15`, `|Δσ| >= 3.5 dB`, `1 km prominence >= 2.5 dB`, same-mode `12/24 d` temporal overlap `>= 0.70` (`1.00` on joint, DESC, and ASC), cross-orbit sign consistency `>= 0.85`, independent GLO-30 `slope <= 3.5°` & `TPI <= 2.0 m`, `NDVI_max_3yr <= 0.145`, programmatic Gate 1 Geofabrik OSM PBF overlap **`0.00%`** at both `150 m` and `100 m` buffers (`< 15%`), `N = 1,000` Monte Carlo `p = 0.000999 < 0.001`, and **100% 6-panel Gate 4 optical-invisibility verification**.

**Exact Gate 2.5 (1 km Flanking GLO-30 Gradient Structure Tensor) Breakdown Across the 9 Verified Reaches:**
- **`1 / 9` (`PASS_DELTA_ABOVE_SOFT_BAND`):** `S2_Selima_CentralSheet-MS-DARK-C863` (cuts orthogonally `~70°` across NNE–SSW Saharan sand streaks).
- **`5 / 9` (`ABSTAIN_LOW_VALID_COVERAGE`):** `A3_Shisr_Dhofar_Apron-MS-DARK-C178`, `C1245`, `C1525`, `C1566`, `C1637` (dead-flat, dune-free Nejd limestone–silt plain where local topographic relief sits below the `2.0 m` GST crest threshold, so no aeolian dune fabric exists to confound the buried channel).
- **`3 / 9` (`SOFT_FLAG_UNRESOLVED_KEEP_FOR_REVIEW`, cleared by Gate 4 visual inspection):** `A3_Shisr_Dhofar_Apron-MS-DARK-C010`, `C967`, `C1029` (soft-flagged for weak regional strike alignment with subtle Nejd escarpment gradient and independently cleared as sinuous, optically invisible, non-dune buried channels in 10 m Sentinel-2 RGB + GLO-30 Gate 4 panels).

| candidate_id | lon (°E) | lat (°N) | length (km) | sinuosity | DESC Δσ (dB) | ASC Δσ (dB) | cross_r | Prom_1km (dB) | Temp_J | Coh_12d | NDVI_3yr | Slope (°) | TPI_500m (m) | G2.5 status | OSM 150m (%) | Nearest OSM (m) | MC p |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|---:|---:|---:|
| S2_Selima_CentralSheet-MS-DARK-C863 | 29.3973 | 20.6517 | 3.264 | 1.2743 | -3.90 | -4.76 | 0.635 | 3.46 | 1.00 | 0.447 | 0.1390 | 0.43 | -1.39 | PASS | 0.00 | None (0 ways) | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C010 | 54.0455 | 18.8817 | 2.897 | 2.0736 | -4.80 | -4.30 | 0.851 | 2.63 | 1.00 | 0.577 | 0.1058 | 0.43 | -0.64 | SOFT_FLAG->G4 | 0.00 | 13180.4 | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C178 | 54.0089 | 18.8339 | 3.617 | 1.9827 | -5.06 | -4.20 | 0.739 | 4.51 | 1.00 | 0.474 | 0.1096 | 0.58 | -0.28 | ABSTAIN (flat) | 0.00 | 6888.5 | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C967 | 53.9648 | 18.6093 | 2.406 | 1.1557 | -4.35 | -3.74 | 0.714 | 3.30 | 1.00 | 0.598 | 0.1063 | 0.21 | -0.94 | SOFT_FLAG->G4 | 0.00 | 829.6 | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C1029 | 53.9365 | 18.5938 | 2.897 | 1.3449 | -4.94 | -4.00 | 0.784 | 2.74 | 1.00 | 0.536 | 0.1115 | 0.27 | -0.76 | SOFT_FLAG->G4 | 0.00 | 1829.9 | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C1245 | 54.0473 | 18.5624 | 3.377 | 1.3850 | -4.21 | -3.76 | 0.917 | 3.79 | 1.00 | 0.563 | 0.1125 | 0.32 | -0.78 | ABSTAIN (flat) | 0.00 | 653.4 | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C1525 | 53.9147 | 18.5140 | 4.696 | 1.1823 | -4.54 | -3.61 | 0.774 | 2.79 | 1.00 | 0.497 | 0.1075 | 0.29 | -0.60 | ABSTAIN (flat) | 0.00 | 266.0 | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C1566 | 53.9729 | 18.5066 | 2.210 | 2.5542 | -4.55 | -3.58 | 0.826 | 2.66 | 1.00 | 0.514 | 0.1126 | 0.21 | -0.49 | ABSTAIN (flat) | 0.00 | 5615.7 | 0.000999 |
| A3_Shisr_Dhofar_Apron-MS-DARK-C1637 | 53.9188 | 18.4886 | 3.270 | 1.1551 | -4.32 | -3.43 | 0.519 | 3.28 | 1.00 | 0.488 | 0.1069 | 0.28 | -0.80 | ABSTAIN (flat) | 0.00 | 1143.9 | 0.000999 |

*Notes on boundary transparency:*
- `A3_Shisr_Dhofar_Apron-MS-DARK-C1245` passes programmatic OSM Gate 1 with **`0.00%`** overlap (`150 m` & `100 m`; nearest mapped feature `highway=service` at **`653.4 m`** east, matching the ~600 m visual estimate in Sentinel-2 RGB); the `3.377 km` sinuous paleochannel body itself is completely natural and optically invisible.
- `A3_Shisr_Dhofar_Apron-MS-DARK-C1525` (`4.696 km`) likewise passes programmatic OSM Gate 1 with **`0.00%`** overlap (`150 m` & `100 m`; nearest mapped `highway=unclassified` track at **`266.0 m`**).
- Two additional optically invisible `A3` dark reaches (`C215`: `Prom_1km = 1.54 dB`, `Prom_2km = 3.28 dB`, `OSM 150m = 0.00%`; `C1719`: `Prom_1km = 1.87 dB`, `Prom_2km = 4.05 dB`, `OSM 150m = 21.83%` crossing `highway=track`) were excluded strictly under the binding `1,000 m prominence >= 2.5 dB` invariant (`C1719` also fails Gate 1 OSM).
- `A2_WadiSahba_YabrinApron-MS-BRIGHT-C1033` (`L = 3.976 km`, `D = +5.0 dB`, `A = +5.2 dB`, `Coh = 0.632`, `NDVI = 0.0763`, `OSM 150m = 0.00%`) is sand-draped across its northern ~75%, but was excluded from the strict optically-invisible catalog because its southern ~25% partially exposes a pale grey interdune gravel corridor aligned with the NNE–SSW dune fabric.

---

## 4. Complete Gate 4 Visual & Gate 1 OSM Audit Breakdown (`33/33` Chips, Zero Abstentions)

- **Frozen 20 m single-orbit pipeline (`PC0_WadiHowar_Lower`, `7/7` reviewed):** `7/7` rejected as ascending swath-edge median-filter bleed halos along `158_A_011` (`R18M1`).
- **Multi-scale 80 m cross-orbit pipeline (`26/26` reviewed across all 9 targets; `26/26` scored by Geofabrik OSM PBF Gate 1):**
  - `9` **VERIFIED_BURIED_PALEOCHANNEL** (`1` in `S2_Selima_CentralSheet`, `8` in `A3_Shisr_Dhofar_Apron`; **`9/9` pass Gate 1 OSM with `0.00%` overlap at `150 m` & `100 m`**)
  - `4` **Exposed limestone scarps / interfluve rims / braided wadis / rock banks** (`A3-BRIGHT-C744`, `C1170`, `C1849` [also fails OSM 150 m at `43.32%`], `C1887`)
  - `3` **Modern Nile floodplain / center-pivot agricultural roads** (`PC0-BRIGHT-C091`, `C838` [fails OSM 150 m at `96.08%`], `C1140` [fails OSM 150 m at `84.01%`])
  - `3` **Visible escarpment sand aprons / incised Nubian Sandstone wadi** (`S2-DARK-C969`, `C997`, `S4-DARK-C1251`)
  - `2` **Active mobile dune field / tongue (`Coh = 0.115–0.150`)** (`A2-DARK-C297`, `C437`)
  - `2` **Optically invisible reaches excluded on strict 1 km prominence (`< 2.5 dB`)** (`A3-DARK-C215`, `C1719` [also fails OSM 150 m at `21.83%`])
  - `1` **Exposed bedrock yardang ridge** (`S4-BRIGHT-C1619`)
  - `1` **Partially visible shallow sand-filled tributary + sub-threshold 1 km prominence** (`PC0-DARK-C325`)
  - `1` **Partially sand-draped interdune gravel corridor** (`A2-BRIGHT-C1033`)

---

## 5. Methods, Invariants, Caveats & Limitations

- **Strict Modality Firewall (`R15M3`):** Zero ML classifiers and zero DEM elevation, slope, or TPI variables enter the radar detector. Copernicus GLO-30 is strictly an independent post-detection evaluator (Gate 2 slope/TPI & Gate 2.5 Gradient Structure Tensor dune check with `relief_min = 2.0 m`).
- **Calibrated Hyper-Arid Bare-Sand NDVI Mask (`R16M1`):** Sentinel-2 L2A PB05 (`-0.1` radiometric offset) bare Saharan quartz sand exhibits empirical 3-year max `NDVI` of `0.106–0.135` (`0.081–0.112` in Rub' al Khali). Enforcing `NDVI_max_3yr <= 0.145` preserved `81.11%–100.00%` bare sand (`21,065.93 km²`, `95.63%` overall) while excising 100% of irrigated Nile/oasis crops; exact per-candidate `NDVI_max_3yr` (`0.1058–0.1390` across all 9 verified reaches) and `p90` are logged in `round18_candidates_audit.csv`.
- **Gate 1 Infrastructure Verification (`OK_LOCAL_GEOFABRIK_PBF`, Rule `R11M4`):** Live Overpass API mirrors suffered HTTP 406/503 throttling on 5/9 windows during initial ingestion; Gate 1 was therefore closed deterministically against official **Geofabrik OSM PBF extracts** (`sudan-261220.osm.pbf`, `egypt-261220.osm.pbf`, `gcc-states-261220.osm.pbf`) with verified `R11M4` bbox containment (`True` on 9/9 windows), exact UTM projection, `150 m` and `100 m` buffer overlap (`< 15%`), and live-Overpass cross-validation on overlapping windows (`S2`: 0 vs 0 ways; `S4`: 2 vs 2 ways; `A4`: 67 vs 65 ways).
- **No S-Band Outside India (`R17M2`) & No `QPDH` Coverage:** Confirmed 0 `QPDH` granules in CMR across Sahara/Arabia and 0 non-India S-band granules in Bhoonidhi; detection relies on symmetric cross-orbit `DHDH` (`HH`, `HV`) L-band persistence + live 12-day `GUNW_V1` InSAR coherence, and **`depth_estimate_m` remains strictly `null`** across all 9 verified reaches.

---

## 6. Saved Deliverables & Provenance Manifests

- **Verified Paleochannel Spatial Catalog:** `catalog/round18_verified_paleochannels.geojson` (`round18_thin_sand/round18_verified_paleochannels.geojson` + `.manifest.json`)
- **Target & Candidate Audit Tables:** `catalog/round18_target_summary.csv`, `catalog/round18_candidates_audit.csv` (+ `.manifest.json`)
- **Complete 33-Chip Gate 4 Visual Audit Log & OSM PBF Gate 1 Audit:** `state/round18_gate4_visual_review.jsonl`, `state/round18_osm_gate1_pbf_results.json` (+ `.manifest.json`)
- **Per-Target Raw Audit JSONs & 6-Panel Chips:** `state/round18_thin_sand/r18_<target>.json`, `state/round18_thin_sand/r18_multiscale_<target>.json`, `outputs/chips/round18_thin_sand/` (34 PNGs)
- **Production Pure-Physics Detector Module:** `src/subterra_sar/discovery/multiscale_lband.py`
- **Publication Figures (`.png` + `.svg` pairs):**
  - `outputs/figures/round18_fig1_thin_sand_physics_regime.png` (`.svg`)
  - `outputs/figures/round18_fig2_verified_paleochannel_showcase.png` (`.svg`)
  - `outputs/figures/round18_fig3_falsification_phase_diagram.png` (`.svg`)
