# HANDOFF — ROUND 16: FULL PHYSICAL FALSIFICATION AUDIT OF R01–R18 & MODALITY FIREWALL (`R15M3`)

**Date (UTC):** 2026-12-19T09:51:12Z
**Headline Verdict:** **0 / 18 Round 14 Thar S-band reaches (`R01`–`R18`, 23.42 km) survive multi-sensor physical falsification (Gates 1, 2, 2.5, 3, and 4).** Leaky Gen-2 evolutionary search (`7260013705553772545`) was halted at 857 candidates and retired under failure rule **`R15M3`** (DEM-to-Gate-2 modality leakage). Round-9 `catalog/verified_anomalies.geojson` remains untouched at **6 features** with `depth_estimate_m: null` (zero fabricated depths, zero unverified promotions).

---

## 1. Executive Summary of Round 16 Actions

1. **Immediate Halt of Leaky Gen-2 ML Search (`R15M3`):**
   - Stopped Computational Discovery experiment `7260013705553772545` at 857 evaluated candidates (`state: COMPLETED`).
   - Logged **`R15M3`** in `state/memory/3_failure_registry.yaml`: **strict input–evaluator modality firewall** banning DEM elevation, slope, or TPI channels from any detector input whenever Gate 2 evaluates on DEM topography.
2. **Full 5-Gate Physical Falsification of All 18 Reaches (`R01`–`R18`):**
   - **Exact 20 m pixel-skeleton matching:** 18/18 reaches reconstructed from Candidate 463 probability maps on all 5 Thar corridors.
   - **Gate 1 (Live Overpass OpenStreetMap):** **12/18 pass, 6/18 REJECT** (`R01`, `R02`, `R05`, `R07`, `R09` overlap overhead `power=line` corridors at 0.0–6.1 m; `R08` runs 36.7 m parallel to `railway=rail` with 30.2% overlap). Additionally, `R16` intersects the 6-lane Amritsar–Jamnagar Expressway (`highway=trunk`, 0.0 m, 10.75% overlap) and `R18` intersects `highway=unclassified` (0.0 m, 12.98% overlap).
   - **Gate 2 (Copernicus GLO-30 Strict Topography):** **16/18 pass, 2/18 REJECT** (`R14` at `TPI_500m = +3.08 m`, `R06` at `+2.34 m`).
   - **Gate 2.5 (Multi-Scale GLO-30 Gradient Structure Tensor + 1 km Flanking Interdune Periodicity):** Standard `relief_min_m = 5.0 m` abstained on flat trough floors; adding 1 km flanking grain (`relief_min_m = 1.5 m`) + `interdune_periodic` flagged **all 4/4 Pugal–Ranjitpura reaches (`R10`–`R13`, TPI −4.29 to −5.14 m)** plus **`R01`, `R15`, and `R17` (`delta = 9.16°`, `f15 = 1.00`)** as interdune confounders.
   - **Gate 3 (Sentinel-2 L2A PB05.10/05.11 2024–2026 Multi-Season 3-Year Max NDVI, 8 cloud-free scenes/corridor):** **0/18 pass `< 0.18` (and 0/18 pass repo strict `<= 0.14`)**. Dry-season medians (May–Jun) sit at `0.06–0.17`, but post-monsoon and winter rabi cropping raises 3-year max NDVI to **`0.186–0.768`** across every single reach (`p90` up to `1.00`).
   - **Gate 4 (18/18 Six-Panel Multimodal Visual Inspection — Zero Abstentions):** Every single 6-panel chip (`outputs/chips/round16_r01_r18/R01..R18_*_gate4_6panel.png`) was visually inspected and logged to `state/gate4_visual_review.jsonl`: **0/18 optically invisible buried paleochannels, 18/18 REJECT**:
     - `8/18` (`R01, R02, R04–R09`): rectangular tilled agricultural parcels (6 with OSM power lines or railway; `R04` with a square farm water tank; `R06` on a `+2.34 m` hilltop).
     - `4/18` (`R10–R13`, Pugal–Ranjitpura): optically exposed blinding-white/gray gypsum/clay surface interdune playas (`RGB_z` up to `+2.97` on `R12`, `TPI = -4.29 to -5.14 m`) — zero sand burial.
     - `4/18` (`R15–R18`, Rawatsar–Pallu): village-edge interdune farmland troughs (`R15, R17, R18`, where bright village double-bounce radar scatterers inflated `R18`'s 3.26 dB shoulder contrast) and a composite expressway + village + dune-crest + plowed-field artifact (`R16`, 2.88 km).
     - `1/18` (`R14`, Khajuwala–Anupgarh): uncultivated `+3.08 m` sand-dune hillock surrounded by irrigated cropland (smooth sand appears radar-dark against rough crops).
     - `1/18` (`R03`, Jaisalmer-NE GPR): optically visible pale sandy piedmont wash emerging below rocky upland and bordering dark irrigated fields (`NDVI_max_3yr = 0.30, p90 = 0.61`, `L = 1.48 km < 2.0 km`).
3. **NASA CMR `NISAR_L2_GCOV_V1` (24 cm L-Band) Live Granule Inventory:**
   - Zero-auth NASA CMR discovered **50 live `NISAR_L2_GCOV_V1` granules** covering these exact 5 Thar corridors (`7` Jaisalmer-NE, `7` Chandan–Lathi, `13` Pugal–Ranjitpura, `15` Khajuwala–Anupgarh, `8` Rawatsar–Pallu; including Dec 2026 dual-frequency `QPDH` and `DHDH` passes).
   - Direct HDF5 byte-range streaming returned **`HTTP 401`** (`urs.earthdata.nasa.gov`) because `SUBTERRA_EDL_TOKEN` in environment has `len=21` (not a full ~900+ char NASA Earthdata Bearer JWT). Panels 5 and 6 in all 18 Gate 4 chips explicitly draw **`UNAVAILABLE`**.

---

## 2. Complete 18-Reach Physical Audit Table (`catalog/round16_r01_r18_full_audit.csv`)

| reach_id   | corridor                |   length_km |   tpi_500m | gate1_pass_strict   | gate2_pass_strict   | gate25_1km_interdune_flag   |   ndvi_max_3yr_mean |   ndvi_dry_mean | gate4_visual_class                            | final_round16_verdict   |
|:-----------|:------------------------|------------:|-----------:|:--------------------|:--------------------|:----------------------------|--------------------:|----------------:|:----------------------------------------------|:------------------------|
| R01        | thar_jaisalmer_ne_gpr   |        1.11 |      -1.19 | False               | True                | True                        |              0.3314 |          0.1018 | AGRICULTURAL_PARCEL_AND_POWERLINE             | FALSIFIED               |
| R02        | thar_jaisalmer_ne_gpr   |        1.06 |       0.82 | False               | True                | False                       |              0.3097 |          0.0881 | AGRICULTURAL_PARCEL_AND_POWERLINE             | FALSIFIED               |
| R03        | thar_jaisalmer_ne_gpr   |        1.48 |      -0.03 | True                | True                | False                       |              0.2967 |          0.0919 | OPTICALLY_VISIBLE_PIEDMONT_WASH_AND_FARM_EDGE | FALSIFIED               |
| R04        | thar_chandan_lathi      |        1.66 |       1.7  | True                | True                | False                       |              0.4765 |          0.0671 | AGRICULTURAL_PARCEL_WITH_FARM_TANK            | FALSIFIED               |
| R05        | thar_chandan_lathi      |        1.06 |      -1.04 | False               | True                | False                       |              0.4754 |          0.064  | AGRICULTURAL_PARCEL_AND_POWERLINE             | FALSIFIED               |
| R06        | thar_chandan_lathi      |        0.87 |       2.34 | True                | False               | False                       |              0.3172 |          0.0656 | AGRICULTURAL_PARCEL_ON_TOPOGRAPHIC_HIGH       | FALSIFIED               |
| R07        | thar_chandan_lathi      |        1.16 |      -0.94 | False               | True                | False                       |              0.2102 |          0.0597 | AGRICULTURAL_PARCEL_AND_POWERLINE             | FALSIFIED               |
| R08        | thar_chandan_lathi      |        1.5  |      -0.39 | False               | True                | False                       |              0.2661 |          0.0829 | RAILWAY_CORRIDOR_AND_AGRICULTURAL_PARCEL      | FALSIFIED               |
| R09        | thar_chandan_lathi      |        0.87 |       0.29 | False               | True                | False                       |              0.1863 |          0.0808 | AGRICULTURAL_PARCEL_AND_POWERLINE             | FALSIFIED               |
| R10        | thar_pugal_ranjitpura   |        1.13 |      -4.81 | True                | True                | True                        |              0.3248 |          0.1716 | EXPOSED_SURFACE_INTERDUNE_PLAYA               | FALSIFIED               |
| R11        | thar_pugal_ranjitpura   |        1.12 |      -4.29 | True                | True                | True                        |              0.246  |          0.1362 | EXPOSED_SURFACE_INTERDUNE_PLAYA               | FALSIFIED               |
| R12        | thar_pugal_ranjitpura   |        0.86 |      -5.14 | True                | True                | True                        |              0.1874 |          0.0847 | EXPOSED_SURFACE_INTERDUNE_PLAYA               | FALSIFIED               |
| R13        | thar_pugal_ranjitpura   |        0.96 |      -4.81 | True                | True                | True                        |              0.273  |          0.1335 | EXPOSED_SURFACE_INTERDUNE_PLAYA               | FALSIFIED               |
| R14        | thar_khajuwala_anupgarh |        1.02 |       3.08 | True                | False               | False                       |              0.3463 |          0.1187 | SAND_DUNE_MOUND_IN_IRRIGATED_CROPLAND         | FALSIFIED               |
| R15        | thar_rawatsar_pallu     |        1.38 |      -3.43 | True                | True                | True                        |              0.7322 |          0.1081 | INTERDUNE_AGRICULTURAL_DEPRESSION             | FALSIFIED               |
| R16        | thar_rawatsar_pallu     |        2.88 |       0.49 | True                | True                | False                       |              0.3552 |          0.1094 | EXPRESSWAY_VILLAGE_PERIPHERY_AND_FARM_MARGINS | FALSIFIED               |
| R17        | thar_rawatsar_pallu     |        1.56 |      -3.87 | True                | True                | True                        |              0.7679 |          0.094  | VILLAGE_EDGE_INTERDUNE_FARMLAND               | FALSIFIED               |
| R18        | thar_rawatsar_pallu     |        1.74 |      -3.83 | True                | True                | False                       |              0.3431 |          0.1044 | VILLAGE_EDGE_INTERDUNE_FARMLAND_AND_ROAD      | FALSIFIED               |

---

## 3. Blueprint for Round 17 — True Dual-Band `L − S` Subsurface Discovery

1. **Unblock NASA Earthdata L-Band (`NISAR_L2_GCOV_V1`):** Save a full Earthdata Login Bearer JWT (~900+ chars, `eyJ...`) as `SUBTERRA_EDL_TOKEN` in **Settings → Credentials** to unlock byte-range HDF5 streaming on the 50 already-indexed Thar granules plus hyper-arid Sahara (Wadi Howar) and Western Thar (Sam–Tanot–Shahgarh dune sea) frames.
2. **Shift Targets Out of Irrigated / Cultivated Fringes:** Focus strictly on **hyper-arid, optically blank sand-sheet / dune domains** (`NDVI_max_3yr <= 0.14`, zero OSM/settlement footprint) — specifically Sahara Selima/Wadi Howar, Western Thar Shahgarh Bulge / Sam–Tanot (west of `70.5°E`), and Rub' al Khali — rather than cropland-interleaved Eastern Thar corridors (`Rawatsar`, `Khajuwala`, `Chandan`).
3. **Enforce Dual-Band Physics & Modality Firewall (`R15M3` + `R16M1`):**
   - Primary subsurface discriminant: **`Δσ_sub = L_HH − S_HH`** in `[3.5, 9.5] dB` (or verified `|L − S|` penetration signature where L-band 24 cm penetrates dry sand while S-band 9.4 cm and 10 m dry optical RGB see blank sand).
   - Restore strict minimum reach length **`>= 2.0 km`** and sinuosity **`>= 1.15`**.
   - Keep DEM channels strictly **outside** any detector input (`R15M3`) so Copernicus GLO-30 Gate 2 and Gate 2.5 remain 100% independent physical falsifiers.
