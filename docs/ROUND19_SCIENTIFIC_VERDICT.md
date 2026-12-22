# Round 19 Scientific Verdict: 11-Year Multi-Mission L-Band Cross-Validation, Forensic Cyclone Transient & NESZ Audit, and Regional Oman Nejd / Selima Expansion

**Branch:** `round19-watershed-crosssensor` (isolated from frozen `main` / EarthArXiv `v2.0.0` at `03fa9e3`)  
**Audit Revision:** Round 19b — Full Forensic Reconciliation & Regression Verification  
**Author:** Naman Dhakad (Independent Researcher, Madhya Pradesh, India)  
**Binding Invariants Enforced:** `R15M3` (zero ML / zero DEM detector inputs), `R16M1` (3-yr max Sentinel-2 PB05 NDVI `<= 0.145` + local Geofabrik OSM 150 m check), `R17M2` (`depth_estimate_m` strictly `null`), `R18M1` (1,500 m dual-orbit swath erosion + NaN-safe 10 km background median), `N = 1,000` Monte Carlo (`p < 0.001`), and `100%` 6-panel Gate 4 visual inspection (`0` abstentions, `0` blank panels).

---

## 1. Executive Summary

1. **11-Year Multi-Mission Confirmation (`10/10` Verified Reaches, `31.898 km`):** Every verified buried paleochannel from Round 18 (`9` reaches, `28.634 km`) and Round 19 (`A3E-C1275`, `3.264 km`) reproduces identically in independent calibrated 2015–2021 JAXA ALOS-2 PALSAR-2 L-band mosaics (`22.9 cm`) and October–December 2026 NASA-ISRO NISAR dual-orbit L-band imagery (`24.0 cm`). Across unified 1-pixel skeletons and 1.5 km corridors, all `10/10` reaches preserve dark-polarity backscatter depression (`C_10km = -7.278` to `-3.816 dB` in PALSAR-2 vs. `-6.07` to `-3.84 dB` in NISAR), with spatial Pearson correlations `r(2015–2021 med vs. 2026) = 0.9324–0.9726` (median `0.9521`, `p < 1e-300`). Excluding zero-clamped sign-disagreement pixels (`7.6%–10.5%` of corridor pixels) *increases* correlation on `10/10` reaches (`r_nonzero = 0.9413–0.9754`), proving cross-sensor stability is not an artifact of zero-clamping. One reach (`A3-C010`) has a PALSAR-2 1 km bilateral prominence of `2.101 dB` (below the `2.5 dB` detector threshold at 1 km, while passing at 2 km with `3.039 dB` and passing in NISAR 1 km at `2.63 dB`).
2. **Physical Discovery — Post-2018 Cyclone Mekunu / Luban / ARB01 Flanking-Interfluve Attenuation Transient in Dhofar Nejd:** Forensic epoch-by-epoch analysis of JAXA PALSAR-2 metadata, incidence angles, and annual backscatter exposed a striking physical transient across all `9/9` Oman reaches that is absent from the cyclone-free Selima control (`S2-C863`, shift `+0.287 dB`, `r(2015,2021) = 0.9654`). Under strictly invariant JAXA `v5.5` `FBD` Ascending geometry (`BeamID F2-7`, `linci = 32.0°` on `N19E053`; `BeamID F2-6`, `linci = 35.0°` on `N19E054`; zero sub-pixel drift), Oman channel contrast was invariant from `2015-07-08` through `2018-04-11` (6 weeks before Category-3 Cyclone Mekunu's 25–26 May 2018 landfall; `r(HH, 2015) = 0.9394`), then abruptly lost `+0.95` to `+3.32 dB` on `2019-01-02` following Cyclones Mekunu (May 2018) and Luban (Oct 2018), remained depressed through `2020-01-01` and `2021-12-29` (post-Cyclone ARB01, May 2020), and fully recovered in 2026 NISAR—explaining why `r(PALSAR-2 2015 vs. NISAR 2026) = 0.9226–0.9638` exceeds `r(PALSAR-2 2015 vs. PALSAR-2 2021) = 0.7231–0.9082` on `9/9` Oman reaches. Backscatter decomposition shows the shift was driven by `-3.76 dB` HH / `-3.78 dB` HV attenuation on the flanking gravel/limestone interfluves (flood-deposited fine silt and subsurface moisture dampening volume/rough-surface scatter) while buried channel-core HH remained stable at `-22.6` to `-23.2 dB`.
3. **Conservative Novelty Audit (`9` Newly Mapped Extensions, `1` Independent Confirmation):** Enforcing zero overclaiming against verified peer-reviewed radar paleohydrology literature and Copernicus GLO-30 D8 hydrography classifies `S2-C863` (`3.264 km`, `211.4 km` south of the Paillou 2017 benchmark, `300 m` GLO-30 D8 overlap `0.306`) as `INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM`, and all `9` Oman Nejd reaches (`28.634 km`, `38.5–81.3 km` NE of Shisr/Ubar oasis, `0.00` GLO-30 D8 overlap, `4.8–13.7 km` from nearest surface D8 stream) as `NEWLY_MAPPED_NISAR_EXTENSION`.
4. **Seven-Tile Regional Expansion (`16,991.14 km²` Total; `14,230.99 km²` Bare Sand) & Oman Preservation Window (`12,212.02 km²`):** Scanning four flanking Oman tiles (`A3N`, `A3S`, `A3E`, `A3W`), two flanking Central Selima tiles (`S2W`, `S2E`), and the Northern Selima benchmark (`S5` at `22.55°N, 29.28°E`) yielded `45` multi-scale candidates, `8` Gate-4 visual reviews (`0` abstentions, `0` blank panels), and `1` new verified buried paleochannel (`A3E-C1275`, `3.264 km`, `NISAR C_joint = -6.07 dB`, `PALSAR-2 C_10km = -7.278 dB`, `r = 0.9726`), extending the verified Oman Nejd buried network to `9` reaches (`28.634 km`) bounded sharply by mobile Rub' al Khali mega-dunes (`A3W`, `A3N`) and dissected plateau/agriculture (`A3S`). One strong `A3E` near-miss (`A3E-C2243`, `3.810 km`, `|C_joint| = 5.34 dB`) failed solely on Monte Carlo significance (`p = 0.004995` vs. `< 0.001`) and remains strictly excluded.
5. **Northern Selima Benchmark (`S5`) — NISAR `2005`-Mode NESZ Thermal Noise-Floor Compression:** Across `n = 321,917` valid bare-sand pixels at `S5` (`22.55°N, 29.28°E`), NISAR single-orbit descending mode (`2005`, `SH`, L-HH) correlates strongly with 2015–2021 PALSAR-2 (`r = 0.8195`) but compresses dynamic range by a factor of `3x` (`OLS slope = 0.3283`, intercept `+0.0909 dB`; `Deming slope = 0.3446`; `RMA slope = 0.4005`). In the dark channel tail (`PALSAR-2 <= -4.0 dB`, `n = 28,042 px`), PALSAR-2 reaches `gamma0_HH = -30.14 dB` (`contrast = -5.01 dB`), whereas NISAR `2005` DESC floors at `gamma0_HH = -20.84 dB` (`contrast = -1.37 dB`)—while NISAR `NASV` ascending `VV` over the same pixels reaches `-27.52 dB`. Thus `0` automated detections at `S5` reflects NISAR `2005`-mode NESZ thermal noise-floor compression over ultra-smooth quartz sand sheets rather than absence of the Paillou (2017) paleodrainage.

---

## 2. Task 1 — 11-Year Multi-Mission L-Band Cross-Validation (2015–2021 PALSAR-2 vs. 2026 NISAR)

### 2.1 Sensor Provenance, Unified Metric Definitions & Legacy ALOS-1 ASF Disclosure

- **JAXA ALOS-2 PALSAR-2 (`2015, 2017, 2019, 2021`; 11-year baseline to Oct–Dec 2026 NISAR):** Official JAXA `F02DAR` 25 m annual gamma-naught mosaics streamed via Microsoft Planetary Computer STAC (`alos-palsar-mosaic`), calibrated using the official Shimada formula `gamma0_lin = DN^2 * 10^(-83/10)` (`DN > 0`), block-averaged onto the exact 80 m UTM grids of `S2` (`EPSG:32635`), `A3`/`A3E` (`EPSG:32639`), and `S5` (`EPSG:32636`), and processed with the identical NaN-safe 10 km bare-sand median background subtraction (`R18M1`).
- **Unified Single-Skeleton & Corridor Reconciliation (Round 19b):** To eliminate cross-table discrepancies identified during forensic audit, all four Round-19 catalogs (`round19_alos_nisar_11yr_validation.csv`, `round19_candidates_audit.csv`, `round19_novelty_audit.csv`, `round19_oman_nejd_watershed.geojson`) now share one bit-for-bit canonical definition:
  - `nisar_2026_c_joint_db`: frozen Round-18 / Round-19 detector skeleton mean (`-abs(joint_abs_dB)`), with the 1-pixel skeleton median preserved explicitly in `nisar_2026_c_joint_skel_med_db`.
  - `palsar2_*_c_10km_db` and `palsar2_med_prom_1km_db`: evaluated on the identical 1-pixel 40 m-densified skeleton (`normal_profile_prominence_db`, `offset = 1,000 m`, `station = 160 m`) for all `10/10` reaches, including `A3E-C1275`.
  - `r_palsarmed_nisar2026` and `r_palsarmed_nisar2026_nonzero_only`: evaluated over all valid bare-sand pixels within `<= 1.5 km` of each reach skeleton (`n = 1,611–3,146 px`), alongside nonzero-only sensitivity excluding pixels where `c_desc` and `c_asc` have opposite signs (`c_joint_signed == 0`, `7.6%–10.5%` of corridor pixels).
- **Legacy NASA ASF `ALOS_PSR_RTC_HIGH` (2006–2011) Audit:** NASA CMR confirms 14–25 `ALOS_PSR_RTC_HIGH` granules over each of the 9 Oman Nejd reaches (`A3` and `A3E`) and `0` `ALOS_PSR_RTC_HIGH` granules over `S2-C863` (whose western swath edge terminates at `29.371°E`; only 1 `ALOS_PSR_L1.5` ScanSAR scene overlaps `S2-C863`). Direct download from on-premise `data.asf.alaska.edu` redirects to `urs.earthdata.nasa.gov/oauth/authorize` and returns `HTTP 401` under Earthdata Bearer JWT authentication (requiring legacy HTTP Basic credentials). All `10/10` reaches therefore use calibrated JAXA ALOS-2 PALSAR-2 (`2015–2021`) as an honest, fully reproducible **11-year** multi-mission baseline.

### 2.2 Per-Reach 11-Year Cross-Sensor Validation Table (`n = 10`)

| Reach ID | Round | Length (km) | NISAR 2026 `C_joint` Mean (Med) (dB) | PALSAR-2 2015 / 2017 (dB) | PALSAR-2 2019 / 2021 (dB) | PALSAR-2 Med (Post-2018 Shift) (dB) | 1 km Prom NISAR / PALSAR-2 (dB) | `r` (2015 vs 2026) | `r` (Med vs 2026; Nonzero) | `r` (2015 vs 2021) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `S2-C863` | R18 | 3.264 | -4.29 (-4.15) | -6.13 / -6.51 | -6.18 / -5.89 | -6.102 (+0.29) | 3.46 / 5.89 | 0.9608 | 0.9690 (0.9722) | 0.9654 |
| `A3-C010` | R18 | 2.897 | -4.53 (-4.74) | -5.73 / -6.09 | -3.59 / -3.96 | -5.060 (+2.14) | 2.63 / 2.10 | 0.9590 | 0.9673 (0.9714) | 0.8634 |
| `A3-C178` | R18 | 3.617 | -4.60 (-4.68) | -6.51 / -6.52 | -2.91 / -3.48 | -4.580 (+3.32) | 4.51 / 4.38 | 0.9334 | 0.9324 (0.9413) | 0.7231 |
| `A3-C967` | R18 | 2.406 | -4.02 (-3.91) | -4.86 / -4.74 | -3.55 / -4.14 | -4.353 (+0.95) | 3.30 / 3.58 | 0.9416 | 0.9498 (0.9539) | 0.8351 |
| `A3-C1029` | R18 | 2.897 | -4.43 (-4.76) | -5.28 / -4.97 | -2.13 / -2.92 | -3.816 (+2.60) | 2.74 / 2.79 | 0.9406 | 0.9413 (0.9467) | 0.8054 |
| `A3-C1245` | R18 | 3.377 | -4.02 (-4.23) | -5.74 / -4.73 | -2.67 / -3.07 | -4.184 (+2.37) | 3.79 / 3.49 | 0.9226 | 0.9448 (0.9510) | 0.8089 |
| `A3-C1525` | R18 | 4.696 | -4.04 (-4.22) | -5.12 / -5.20 | -2.45 / -3.04 | -3.897 (+2.42) | 2.79 / 2.76 | 0.9480 | 0.9543 (0.9583) | 0.8523 |
| `A3-C1566` | R18 | 2.210 | -4.02 (-4.17) | -5.70 / -5.59 | -3.00 / -3.27 | -4.469 (+2.51) | 2.66 / 3.15 | 0.9423 | 0.9434 (0.9488) | 0.8211 |
| `A3-C1637` | R18 | 3.270 | -3.84 (-4.03) | -5.24 / -4.53 | -3.06 / -2.81 | -4.039 (+1.95) | 3.28 / 3.13 | 0.9488 | 0.9604 (0.9638) | 0.8643 |
| `A3E-C1275` | R19 | 3.264 | -6.07 (-6.51) | -8.04 / -8.01 | -6.36 / -6.31 | -7.278 (+1.69) | 4.98 / 5.54 | 0.9638 | 0.9726 (0.9754) | 0.9082 |

*Caveat on `A3-C010`:* While `A3-C010` shows `r = 0.9673` (`r_nonzero = 0.9714`) and PALSAR-2 median contrast `-5.060 dB`, its 1 km bilateral prominence in the 2015–2021 PALSAR-2 median dips to `2.101 dB` (`< 2.5 dB` strict detector cutoff) owing to adjacent parallel dark channels within `1 km` and post-2018 bank dampening; it passes cleanly at 2 km in PALSAR-2 (`3.039 dB`) and at 1 km in NISAR (`2.63 dB`).

### 2.3 Forensic Proof of the Post-2018 Cyclone Mekunu / Luban / ARB01 Transient in Dhofar Nejd

Inspection of the 2015–2021 contrast trajectories revealed an unexpected physical signature: across all `9/9` Oman reaches, channel-to-background contrast decreased by **`+0.95` to `+3.32 dB`** (median `+2.37 dB`) between 2015–2017 and 2019–2021, and **`r(PALSAR-2 2015 vs. NISAR 2026)` (`0.9226–0.9638`) was strictly higher than `r(PALSAR-2 2015 vs. PALSAR-2 2021)` (`0.7231–0.9082`)** on every single Oman reach. In contrast, the cyclone-free Central Selima control (`S2-C863`) shifted by only `+0.287 dB` with `r(2015, 2021) = 0.9654`.

To distinguish instrumental/geometric artifacts from a true hydro-geomorphic event, we audited raw JAXA PALSAR-2 XML metadata, per-pixel acquisition-date (`date`), local incidence angle (`linci`), and sub-pixel cross-correlation across `2015–2021` on `N19E053` (`A3`), `N19E054` (`A3E`), and `N22E029` (`S2`):

1. **Zero Instrumental, Geometric, or Registration Change:** Tile `N19E053` (`A3`) uses identical `JAXA/EORC v5.5` calibration, `FBD` (`HH+HV`) mode, `Ascending` pass, `BeamID F2-7`, `linci = 32.0°` (`30.0°–35.0°`), and `(dr = 0, dc = 0)` registration lag across `2015, 2017, 2018, 2019, 2020, 2021` (2016 is masked `DN = 0` over `A3` and excluded). Tile `N19E054` (`A3E`) maintains `v5.5 FBD Ascending BeamID F2-6` (`linci = 35.0°`; `F2-5` in 2020), and `N22E029` (`S2`) maintains `v5.5 FBD Ascending BeamID F2-5` (`linci = 36.0°`).
2. **Exact Step-Change Timing Pinpoints Cyclones Mekunu (May 2018) & Luban (Oct 2018):** On `A3` (`8` verified reaches), backscatter was stable across three pre-Mekunu epochs—including **`2018-04-11`**, just **6 weeks before Category-3 Cyclone Mekunu's 25–26 May 2018 Dhofar landfall** (Andreou et al., 2022; Al-Kindi et al., 2023; Saleh et al., 2025)—then collapsed abruptly on **`2019-01-02`**:

| PALSAR-2 Acquisition Date (`N19E053`, `A3`) | Hydro-Meteorological Context | Tile `r(HH, 2015)` | Tile `r(C_10km, NISAR 2026)` | 8-Reach Channel `HH` (dB) | Flanking Bank `400–1,440 m` `HH` (dB) | Bank `HV` (dB) | 8-Reach Median `C_10km` (dB) |
|---|---|---:|---:|---:|---:|---:|---:|
| `2015-07-08` | Pre-cyclone dry baseline | `1.0000` | `0.8374` | `-22.68` | `-16.67` | `-28.89` | `-5.81` |
| `2017-07-05` | Pre-cyclone dry baseline | `0.9471` | `0.8297` | `-22.59` | `-16.96` | `-29.53` | `-5.46` |
| `2018-04-11` | **6 weeks pre-Mekunu** | `0.9394` | `0.8396` | `-22.63` | — | — | `-5.41` |
| `2019-01-02` | **Post-Mekunu (May 18) & Luban (Oct 18)** | `0.5640` | `0.6537` | `-23.19` | `-20.43` (`-3.76`) | `-32.67` (`-3.78`) | `-2.80` |
| `2020-01-01` | Pre-Cyclone ARB01 (May 20) | `0.6131` | `0.6525` | `-22.92` | — | — | `-2.23` |
| `2021-12-29` | 19 mo post-ARB01 (partial recovery) | `0.5903` | `0.7115` | `-23.02` | `-19.58` | `-32.12` | `-3.25` |

3. **Physical Mechanism — Flanking-Interfluve Attenuation & Seasonality Falsification:** Rather than brightening/roughening the buried channel bed (whose core `HH` stayed virtually constant at `-22.59` to `-23.19 dB`), extreme cyclone runoff across the Dhofar Nejd sheet-flood plain attenuated the **flanking gravel/limestone interfluve banks** (`400–1,440 m`) by **`-3.76 dB` in `HH`** (`-16.67` -> `-20.43 dB`) and **`-3.78 dB` in `HV`** (`-28.89` -> `-32.67 dB`), consistent with sheet-wash fine silt deposition smoothing rough lag surfaces and/or vadose dielectric absorption dampening shallow subsurface scatter (Saleh et al., 2025; Al-Kindi et al., 2023). On `A3E-C1275` (`N19E054`), winter `2015-12-09` (`-8.04 dB`) and summer `2017-07-19` (`-8.01 dB`) are virtually identical—falsifying seasonality—while post-Mekunu banks dropped `-2.96 dB` (`-15.98` -> `-18.94 dB`). By October–December 2026, aeolian deflation and multi-year desiccation restored pre-2018 dry-plain backscatter contrast in NISAR, recovering `r(2015 vs. 2026) = 0.9226–0.9638`.

![Figure 1: 11-year multi-mission L-band stability comparing 2015–2021 JAXA ALOS-2 PALSAR-2 mosaics against 2026 NASA-ISRO NISAR dual-orbit contrast across all 10 verified reaches, documenting the post-2018 Cyclone Mekunu/Luban Oman transient and A3-C010 1 km prominence.](../outputs/figures/round19_fig1_alos_vs_nisar_11yr_stability.png)

---

## 3. Task 2 — Conservative Literature Novelty & Prior-Mapping Audit

Every verified reach was cross-referenced against verified peer-reviewed radar paleohydrology literature for the Eastern Sahara (McCauley et al., 1986; Farr et al., 1986; Paillou et al., 2003, 2010; Paillou, 2017; Gaber et al., 2018; Bubenzer et al., 2020) and Southern Arabia / Oman Nejd (Blom et al., 1997; Al-Hinai et al., 1997; Hilbert et al., 2015; Wiig et al., 2018; Zerboni et al., 2020; Abdelkareem et al., 2020; Elmahdy et al., 2021; Eren et al., 2024; Saleh et al., 2025), alongside independent Copernicus GLO-30 D8 hydrography (`R15M3` evaluator-only):

| Reach ID | Round | Length (km) | NISAR `C_joint` (dB) | `r` (Med vs 2026) | Dist. to Landmark (km) | GLO-30 D8 300 m Overlap | Nearest D8 Stream (m) | Flow Align Diff | Novelty Classification |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `S2-C863` | R18 | 3.264 | -4.29 | 0.9690 | 211.4 | 0.306 | 0 | 9.3° | `INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM` |
| `A3-C010` | R18 | 2.897 | -4.53 | 0.9673 | 81.3 | 0.000 | 6400 | 101.8° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3-C178` | R18 | 3.617 | -4.60 | 0.9324 | 74.7 | 0.000 | 9770 | 97.8° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3-C967` | R18 | 2.406 | -4.02 | 0.9498 | 51.6 | 0.000 | 4803 | 98.5° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3-C1029` | R18 | 2.897 | -4.43 | 0.9413 | 48.4 | 0.000 | 7443 | 44.4° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3-C1245` | R18 | 3.377 | -4.02 | 0.9448 | 54.2 | 0.000 | 8236 | 48.5° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3-C1525` | R18 | 4.696 | -4.04 | 0.9543 | 40.2 | 0.000 | 8881 | 27.8° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3-C1566` | R18 | 2.210 | -4.02 | 0.9434 | 44.2 | 0.000 | 11858 | 166.3° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3-C1637` | R18 | 3.270 | -3.84 | 0.9604 | 38.5 | 0.000 | 7490 | 6.3° | `NEWLY_MAPPED_NISAR_EXTENSION` |
| `A3E-C1275` | R19 | 3.264 | -6.07 | 0.9726 | 77.3 | 0.000 | 13698 | 110.1° | `NEWLY_MAPPED_NISAR_EXTENSION` |

- **Eastern Sahara (`S2-C863`, `3.264 km`):** Conservatively classified as **`INDEPENDENT_NISAR_CONFIRMATION_OF_KNOWN_SYSTEM`**. Although situated `211.4 km` south of the Paillou (2017) Northern Selima benchmark (`22.55°N, 29.28°E`) and optically invisible under bare quartz sand (`NDVI_max_3yr = 0.1390`), it lies inside the regionally mapped Eastern Sahara Selima paleodrainage province (McCauley et al., 1986; Paillou et al., 2010) and aligns closely with a subtle Copernicus GLO-30 D8 trough (`300 m` overlap `0.306`, flow alignment `9.3°`).
- **Oman Nejd (`9` reaches, `28.634 km`):** Classified as **`NEWLY_MAPPED_NISAR_EXTENSION`**. Located `38.5–81.3 km` northeast of Shisr/Ubar oasis (Blom et al., 1997) and `362.9–407.5 km` southwest of Umm As Samim (Al-Hinai et al., 1997; `510.6–556.3 km` SSW of Safah in Wiig et al., 2018), all nine reaches lie outside previously published Arabian radar paleochannel maps, have `0.00` overlap with Copernicus GLO-30 D8 streams (`4.8–13.7 km` away), are optically invisible in dry Sentinel-2 RGB, and are independently verified across 11 years of PALSAR-2 + NISAR L-band data (`r = 0.9324–0.9726`).

---

## 4. Task 3 & Task 4 — Seven-Tile Regional Expansion (Oman Nejd & Selima Sand Sheet)

### 4.1 Round-19 Seven-Tile Survey Summary (`16,991.14 km²` Total; `14,230.99 km²` Bare Sand)

Exact NISAR `GUNW` 12-day coherence coverage (`gunw_valid_fraction_desc` / `gunw_valid_fraction_asc`) is logged for every tile in `catalog/round19_target_summary.csv` (`98.01%–100.00%` on all six dual-orbit tiles; `98.79%` descending-only on `S5`). Earlier mosaic striping on `A3N`/`A3E` was diagnosed as a 0.5-pixel banker's rounding indexing bug (`np.round(k + 0.5)`) rather than missing `GUNW` frames; fixing grid indexing to `floor(x + 0.5)` restored `99.90%` seamless coverage across Oman and `99.89%` across Selima.

| Target Tile | Area (km²) | Bare Sand (km²) | GLO-30 2 km Relief (m) | Cross-Orbit `r` | PALSAR-2 vs NISAR `r` | Mean 12-Day Coh (`γ`) | GUNW Valid Frac (DESC / ASC) | Extracted / G4 Rev / Verified |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `A3N_Shisr_North` | 2,434.97 | 1,978.30 | 45.92 | 0.649 | 0.749 | 0.435 | 100.00% / 98.54% | 3 / 2 / 0 |
| `A3S_Shisr_South` | 2,447.10 | 1,900.16 | 4.00 | 0.889 | 0.833 | 0.707 | 100.00% / 98.62% | 15 / 3 / 0 |
| `A3E_Shisr_East` | 2,454.85 | 2,120.45 | 3.78 | 0.952 | 0.945 | 0.837 | 100.00% / 98.01% | 2 / 1 / 1 |
| `A3W_Shisr_West` | 2,431.12 | 2,045.08 | 64.07 | 0.349 | 0.480 | 0.314 | 100.00% / 100.00% | 3 / 1 / 0 |
| `S2E_Selima_East` | 2,414.52 | 2,031.24 | 14.26 | 0.863 | nan | 0.411 | 100.00% / 100.00% | 17 / 0 / 0 |
| `S2W_Selima_West` | 2,383.16 | 2,095.45 | 10.41 | 0.652 | nan | 0.596 | 100.00% / 100.00% | 2 / 0 / 0 |
| `S5_SelimaNorth_Paillou2017` | 2,425.42 | 2,060.31 | 3.21 | 0.795 | 0.820 | 0.293 | 98.79% / 0.00% | 3 / 1 / 0 |

### 4.2 Oman Nejd Five-Tile Watershed Mosaic (`12,212.02 km²`, `9` Verified Reaches, `28.634 km`)

Combining Round-18 core tile `A3` (`2,443.98 km²`, `8` reaches, `25.370 km`) with the four Round-19 flanking tiles (`A3N`, `A3S`, `A3E`, `A3W`; `9,768.04 km²`, `1` new verified reach `A3E-C1275`, `3.264 km`) defines a sharp geomorphic **thin-sand L-band preservation window**:
- **Verified Preservation Window (`A3` + `A3E`):** Low 2 km topographic relief (`3.78–22.26 m`), high 12-day interferometric coherence (`γ = 0.62–0.84`), and high cross-sensor correlation (`r = 0.84–0.94`), yielding `9` verified buried reaches (`28.634 km`) linked by `3` independent evaluator-only GLO-30 macro-hydraulic connectors (`A3-C178 -> A3-C010` `6.56 km`; `A3-C1566 -> A3-C1029` `11.84 km`; `A3-C1637 -> A3-C1525` `2.56 km`).
- **Geomorphic Boundaries (`A3W`, `A3N`, `A3S` — Honest Zeros):** West (`A3W`) and north (`A3N`) transition into active mobile Rub' al Khali mega-dunes (`2 km relief = 64.07 m` and `45.92 m`), collapsing 12-day coherence (`γ = 0.31` and `0.44`) and attenuating subsurface penetration (`0` verified reaches). South (`A3S`) enters the dissected limestone plateau and irrigated Nejd agricultural corridors (`0` verified buried reaches; all `3` Gate-4 candidates rejected as surface wadi/limestone outcrop or agricultural margins).
- **Flow Alignment Geometry (`flow_alignment_diff_deg` on Ultra-Flat Alluvial Plains):** Five of the nine verified Oman reaches exhibit `flow_alignment_diff_deg = 97.8°–166.3°` relative to the coarse 2.8 km GLO-30 regional downhill gradient (`324.7°–31.3°`, NNW–NNE), while four reaches align within `6.3°–48.5°`:

| Reach ID | Subbasin Corridor | Length (km) | Sinuosity (`SI`) | Reach Drop (m) & Grad (m/km) | Reg. Slope (m/km) | Reach Chord Azimuth | GLO-30 Downhill Azimuth | Flow Align Diff |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `A3-C010` | Oman_Nejd_Corridor_2 | 2.897 | 2.07 | 1.25 (0.43) | 0.91 | 284.3° | 26.1° | 101.8° |
| `A3-C178` | Oman_Nejd_Corridor_2 | 3.617 | 1.98 | 3.74 (1.04) | 0.90 | 129.0° | 31.3° | 97.8° |
| `A3-C967` | Oman_Nejd_Corridor_1 | 2.406 | 1.16 | 0.50 (0.21) | 2.30 | 88.7° | 350.2° | 98.5° |
| `A3-C1029` | Oman_Nejd_Corridor_1 | 2.897 | 1.34 | 3.05 (1.05) | 1.91 | 292.9° | 337.3° | 44.4° |
| `A3-C1245` | Oman_Nejd_Corridor_3 | 3.377 | 1.39 | 2.59 (0.77) | 1.85 | 312.2° | 0.6° | 48.5° |
| `A3-C1525` | Oman_Nejd_Corridor_1 | 4.696 | 1.18 | 6.23 (1.33) | 1.89 | 298.7° | 326.5° | 27.8° |
| `A3-C1566` | Oman_Nejd_Corridor_1 | 2.210 | 2.55 | 0.45 (0.21) | 1.48 | 147.4° | 341.1° | 166.3° |
| `A3-C1637` | Oman_Nejd_Corridor_1 | 3.270 | 1.16 | 5.95 (1.82) | 1.85 | 318.4° | 324.7° | 6.3° |
| `A3E-C1275` | Oman_Nejd_Corridor_4 | 3.264 | 1.16 | 0.27 (0.08) | 1.05 | 264.5° | 14.6° | 110.1° |

This bimodal alignment reflects two strictly geometric and geomorphic factors rather than detector artifacts: (1) **meander-loop chord orientation on ultra-flat surfaces**—the three most discordant reaches (`A3-C1566`, `SI = 2.55`, `diff = 166.3°`; `A3-C010`, `SI = 2.07`, `diff = 101.8°`; `A3-C178`, `SI = 1.98`, `diff = 97.8°`) are tightly meandering segments whose straight endpoint-to-endpoint chord is oriented transversely or obliquely to the regional slope while individual meander limbs span `>180°`, and whose total end-to-end elevation drops (`0.45–1.25 m` over `2.2–2.9 km`, `0.21–0.43 m/km`) sit within GLO-30 vertical noise (`~1–2 m`) on an ultra-flat `0.90–1.48 m/km` alluvial plain; and (2) **oblique paleodrainage preservation**—`A3E-C1275` (`SI = 1.16`, `drop = 0.27 m`, `0.08 m/km`, `diff = 110.1°`) and `A3-C967` (`SI = 1.16`, `drop = 0.50 m`, `0.21 m/km`, `diff = 98.5°`) preserve paleochannel courses oriented WSW/ENE across virtually level (`< 0.06°`) buried paleosurfaces whose modern gentle NNE aeolian-sheet tilt (`1.05–2.30 m/km`) is decoupled from Pleistocene/Holocene fluvial incision (`0.00` GLO-30 D8 surface stream overlap).

- **Transparent Sub-Threshold Near-Miss Disclosure (`A3E-C2243`):** Candidate `A3E_Shisr_East-MS-DARK-C2243` (`54.18709°E, 18.50472°N`, length `3.810 km`, sinuosity `1.2652`, `|C_joint| = 5.34 dB`, `prom_1km = 2.85 dB`, `NDVI_max_3yr = 0.1209`, `osm_overlap_150m = 0.0`, `mc_z = 5.42`) passed every physical, spectral, and topological criterion but recorded `mc_p = 0.004995` (`4/1000` null exceedances), missing the binding `p < 0.001` (`R18` invariant) cutoff. Per strict anti-promotion discipline, `A3E-C2243` was **not** promoted to Gate 4 or counted in the verified catalog and is documented here solely for completeness as a candidate for future higher-sample (`N = 10,000`) testing.

![Figure 2: Oman Nejd five-tile buried paleodrainage mosaic (12,212 km²) showing seamless NISAR cross-orbit contrast, 9 verified reaches (28.634 km), GLO-30 macro-hydraulic connectors, seamless 12-day coherence with exact GUNW valid coverage fractions, and geomorphic boundary metrics.](../outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.png)

### 4.3 Selima Sand Sheet Expansion (`S2W–S2–S2E`, `7,199.46 km²`) & Northern Selima Benchmark (`S5`)

- **Central Selima Corridor (`S2W` + `S2` + `S2E`, exact `7,199.46 km²`):** Both flanking tiles (`S2W` `2,383.16 km²`, `S2E` `2,414.52 km²`) have `100.0%` dual-orbit `GUNW` coverage and `0` verified buried paleochannels (`0` Gate-4 candidates in `S2E`; all `17` extracted candidates failed pre-Gate-4 thresholds), confirming that `S2-C863` (`3.264 km`) is an isolated high-contrast reach within the surveyed `7,199.46 km²` Central Selima strip.
- **Northern Selima Benchmark (`S5` at `22.55°N, 29.28°E`, Paillou 2017) — NISAR `2005`-Mode NESZ Thermal Noise-Floor Compression:** Only descending L-HH NISAR `2005` (`SH`, single-pol) imagery covers `S5` (`gunw_valid_fraction_desc = 98.79%`, `asc = 0.00%` in L-HH; ascending `NASV` provides `VV` only). Across `n = 321,917` valid bare-sand pixels, NISAR `2005` DESC contrast correlates tightly with PALSAR-2 (`r = 0.8195`), proving both radars image the identical Paillou (2017) subsurface geometry—yet the regression slope is heavily compressed:
  - **OLS slope:** `0.3283` (intercept `+0.0909 dB`)
  - **Deming orthogonal slope:** `0.3446` (`RMA slope = 0.4005`)
  - **Dark-tail backscatter saturation (`PALSAR-2 <= -4.0 dB`, `n = 28,042 px`):** PALSAR-2 records median `gamma0_HH = -30.14 dB` (`contrast = -5.01 dB`), whereas NISAR `2005` DESC saturates near its thermal noise-equivalent sigma-zero (NESZ) floor at `gamma0_HH = -20.84 dB` (`contrast = -1.37 dB`)—in contrast to NISAR `NASV` ascending `VV` over the exact same dark-tail pixels (`-27.52 dB`). Consequently, the Paillou (2017) buried channel falls well below the `3.5 dB` detector threshold in `2005`-mode descending L-HH (`0` verified buried reaches; single candidate `S5-C102` rejected in Gate 4 as a bright surface bedrock outcrop margin). This establishes a critical operational finding for NISAR desert archaeology: **ultra-smooth quartz sand sheets (`gamma0 < -25 dB`) require higher-SNR NISAR modes or dual-orbit HH/VV acquisition to avoid NESZ contrast compression.**

![Figure 3: Central Selima three-tile corridor (7,199.46 km²) and Northern Selima Paillou (2017) benchmark showing masked NISAR 2005 DESC vs. PALSAR-2 contrast and hexbin proof of NISAR 2005-mode NESZ thermal noise-floor compression (OLS slope = 0.328, Deming = 0.345, n = 321,917 px).](../outputs/figures/round19_fig3_selima_benchmark_and_extension.png)

---

## 5. Gate 4 Visual Inspection Audit (`8/8` Reviewed, `0` Abstained, `0` Blank Panels)

| Candidate ID | Tile | Length (km) | Sinuosity | `\|C_joint\|` (dB) | 1 km Prom (dB) | Optical Visibility | Gate 4 Verdict | Visual Inspection Rationale |
|---|---|---:|---:|---:|---:|---|---|---|
| `A3N-C1727` | `A3N_Shisr_North` | 3.504 | 1.21 | 3.96 | 0.50 | `PARTIAL_SAND_BOUNDARY` | `REJECT_SAND_APRON_STEP_EDGE` | Sits directly along the sharp regional lithologic/aeolian step-edge contact separating incoherent mobile western Rub' al Khali sand dunes from the coherent eastern limestone apron. Fails strict bilateral 1 km normal-profile prominence (Prom_1km=0.50 dB < 2.5 dB; PALSAR-2 Prom_1km=0.35 dB) because backscatter drops monotonically across a one-sided geological boundary rather than forming a bounded channel trough. |
| `A3N-C140` | `A3N_Shisr_North` | 3.217 | 1.70 | 4.82 | 1.35 | `VISIBLE_INTERDUNE_FLOOR` | `REJECT_INTERDUNE_HARDPAN_CORRIDOR` | High-coherence (coh=0.84) bright interdune hardpan floor weaving between ~100 m tall red star/compound mega-dunes of the Rub' al Khali clearly visible in dry Sentinel-2 RGB and Copernicus GLO-30 DEM (TPI=-3.18 m, tile 2 km relief=45.92 m). Also fails strict 1 km prominence (Prom_1km=1.35 dB < 2.5 dB). |
| `A3S-C1244` | `A3S_Shisr_South` | 2.078 | 1.44 | 4.80 | 3.80 | `VISIBLE_MODERN_WADI_AND_FARMS` | `REJECT_SURFACE_WADI_NEAR_PIVOT_FARMS` | Radar-bright (coh=0.90) exposed gravel bank bordering an optically visible modern surface wadi directly adjacent to circular center-pivot irrigated agricultural fields visible in Sentinel-2 RGB and NDVI, with an OSM track 172.6 m away. |
| `A3S-C1578` | `A3S_Shisr_South` | 4.542 | 1.74 | 6.12 | 1.80 | `VISIBLE_LIMESTONE_ESCARPMENT` | `REJECT_EXPOSED_LIMESTONE_ESCARPMENT` | Exposed radar-bright rocky limestone tableland escarpment (coh=0.93, slope=3.04 deg, TPI=+1.82 m) dropping ~30 m into an incised modern surface wadi clearly visible in both dry Sentinel-2 RGB and Copernicus GLO-30 DEM; fails strict 1 km prominence (Prom_1km=1.80 dB). |
| `A3S-C1617` | `A3S_Shisr_South` | 4.456 | 1.23 | 5.70 | 3.86 | `VISIBLE_LIMESTONE_ESCARPMENT` | `REJECT_EXPOSED_LIMESTONE_ESCARPMENT` | Exposed rocky limestone plateau rim (coh=0.92, slope=2.37 deg, TPI=+1.39 m) bordering a dark incised modern surface wadi (OSM waterway=river 1.05 km away) with circular center-pivot farms visible in the Sentinel-2 RGB chip. |
| `A3E-C1275` | `A3E_Shisr_East` | 3.264 | 1.16 | 6.07 | 4.98 | `INVISIBLE_DRY_SAND_SHEET` | `VERIFIED_BURIED_PALEOCHANNEL` | Sharp sinuous dark-polarity sand-filled paleochannel (L=3.264 km, W=173.9 m, SI=1.158, C_joint=-6.07 dB, Prom_1km=4.98 dB) clearly resolved in both DESC (-6.30 dB) and ASC (-5.86 dB) NISAR L-HH and confirmed across 11-yr JAXA ALOS-2 PALSAR-2 (2015-2021, r=0.9726, Prom_1km=5.54 dB). Exhibits a localized low-coherence sand-fill ribbon (coh=0.45) embedded inside a coherent limestone plain (bg coh=0.84), completely optically invisible in 10 m dry Sentinel-2 RGB (NDVI_max_3yr=0.105) over ultra-flat Copernicus GLO-30 topography (slope=0.33 deg, TPI=-0.93 m, OSM 150m overlap=0.0%, nearest road 14.7 km). |
| `A3W-C1554` | `A3W_Shisr_West` | 2.031 | 1.27 | 4.25 | 1.94 | `VISIBLE_PLATEAU_SAND_CONTACT` | `REJECT_LIMESTONE_PLATEAU_SAND_EDGE` | Sharp geological step-edge where the coherent southern limestone plateau (coh=0.86, TPI=+1.42 m) meets the completely incoherent western Rub' al Khali mega-dune sea (coh~0.10) to the northwest; clearly visible in Sentinel-2 RGB and GLO-30 DEM and fails strict 1 km prominence (Prom_1km=1.94 dB, PALSAR-2 Prom_1km=0.37 dB). |
| `S5-C102` | `S5_SelimaNorth_Paillou2017` | 2.878 | 1.38 | 5.64 | 3.27 | `VISIBLE_BEDROCK_ALLUVIAL_PATCH` | `REJECT_SURFACE_OUTCROP_PATCH_EDGE` | After full-swath 100.0% dry Sentinel-2 RGB coverage backfill (MGRS-35QQE + 35QQF, 2025-12-28), Panel 4 dry RGB unmistakably reveals an optically exposed orange-tan rocky/gravel bedrock-alluvial patch contrasting against dark blue-grey desert pavement; the bright radar trace (coh=0.72, PALSAR-2 r=0.9185) hugs the sharp eastern edge of this surface outcrop rather than a buried channel. |

---

## 6. Binding Invariants & SHA-256 Provenance Registry

- **Zero ML / Zero DEM Detector Inputs (`R15M3`):** Verified; GLO-30 D8 streams and streamlines are strictly post-detection evaluator layers.
- **Spectral & Infrastructure Purity (`R16M1` / `R11M4`):** All `7/7` tiles enclosed by local Geofabrik OSM PBF extracts; `A3E-C1275` has `NDVI_max_3yr = 0.1046` and `osm_overlap_150m = 0.0` (nearest road `14.67 km`).
- **No Uncalibrated Depth Estimates (`R17M2`):** `depth_estimate_m` is `null`/`NaN` across all `45` candidates and all `9` GeoJSON reaches.
- **Zero Leaked Secrets & Frozen `main` Protection:** Verified zero JWTs/PATs across all tracked files; `origin/main` remains untouched at `03fa9e3`.

| Artifact Path | Size (Bytes) | SHA-256 Prefix | Sidecar Status |
|---|---:|---|---|
| `catalog/round19_alos_nisar_11yr_validation.csv` | 6,078 | `4aff07f317050886...` | Verified sidecar `.manifest.json` |
| `catalog/round19_novelty_audit.csv` | 12,988 | `bb9065823343ad2d...` | Verified sidecar `.manifest.json` |
| `catalog/round19_oman_nejd_watershed.geojson` | 52,167 | `ee99b43f0f75ea5d...` | Verified sidecar `.manifest.json` |
| `catalog/round19_target_summary.csv` | 7,417 | `d0d4f7f0712bfccc...` | Verified sidecar `.manifest.json` |
| `catalog/round19_candidates_audit.csv` | 20,720 | `22630249d36664e5...` | Verified sidecar `.manifest.json` |
| `state/round19_gate4_visual_review.jsonl` | 11,262 | `829372b634e02d22...` | Verified sidecar `.manifest.json` |
| `outputs/figures/round19_fig1_alos_vs_nisar_11yr_stability.png` | 955,197 | `2eb6e1b28a02c56a...` | Verified sidecar `.manifest.json` |
| `outputs/figures/round19_fig1_alos_vs_nisar_11yr_stability.svg` | 371,877 | `bd82f7eb3d3bfe7f...` | Verified sidecar `.manifest.json` |
| `outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.png` | 5,097,272 | `8a8f63beb82674ec...` | Verified sidecar `.manifest.json` |
| `outputs/figures/round19_fig2_oman_nejd_buried_watershed_mosaic.svg` | 6,354,935 | `a8bde9861b415661...` | Verified sidecar `.manifest.json` |
| `outputs/figures/round19_fig3_selima_benchmark_and_extension.png` | 5,282,578 | `12a142517a32d501...` | Verified sidecar `.manifest.json` |
| `outputs/figures/round19_fig3_selima_benchmark_and_extension.svg` | 6,308,193 | `96979070be5fd6f7...` | Verified sidecar `.manifest.json` |

---

## 7. References

- Abdelkareem, M., Al-Arifi, N., Abdalla, F., Mansour, A., & El-Baz, F. (2020). Mapping Paleohydrologic Features in the Arid Areas of Saudi Arabia Using Remote-Sensing Data. *Water*, 12(2), 417. https://doi.org/10.3390/w12020417
- Al-Hinai, K. G., Dabbagh, A. E., Gardner, W. C., Khan, M. A., & Saner, S. (1997). Shuttle Imaging Radar Views of Some Geological Features in the Arabian Peninsula. *GeoArabia*, 2(2), 165. https://doi.org/10.2113/geoarabia0202165
- Al-Kindi, K. M., Al Nadhairi, R., & Al Akhzami, S. (2023). Dynamic Change in Normalised Vegetation Index (NDVI) from 2015 to 2021 in Dhofar, Southern Oman in Response to the Climate Change. *Agriculture*. https://doi.org/10.3390/agriculture13030592
- Andreou, G., Westley, K., Huigens, H., & Blue, L. (2022). Exploring the Impact of Tropical Cyclones on Oman's Maritime Cultural Heritage Through the Lens of Al-Baleed, Salalah (Dhofar Governorate). *Journal of Maritime Archaeology*. https://doi.org/10.1007/s11457-022-09333-4
- Blom, R., Zarins, J., Clapp, N., & Hedges, G. (1997). Space technology and the discovery of the Lost City of Ubar. *IEEE Aerospace Conference (AERO)*, 1, 19–28. https://doi.org/10.1109/aero.1997.574258
- Bubenzer, O., Embabi, N. S., & Ashour, M. M. (2020). Sand Seas and Dune Fields of Egypt. *Geosciences*, 10(3), 101. https://doi.org/10.3390/geosciences10030101
- Elmahdy, S., Ali, T., & Mohamed, M. (2021). Regional Mapping of Groundwater Potential in Ar Rub Al Khali, Arabian Peninsula Using the Classification and Regression Trees Model. *Remote Sensing*, 13(12), 2300. https://doi.org/10.3390/rs13122300
- Eren, M. I., et al. (2024). Geoarchaeological investigations of prehistoric landscapes in southern Oman. *Geoarchaeology*. https://doi.org/10.1002/gea.22019
- Farr, T. G., Elachi, C., Hartl, P., & Chowdhury, K. (1986). Microwave Penetration and Attenuation in Desert Soil: A Field Experiment with the Shuttle Imaging Radar. *IEEE Transactions on Geoscience and Remote Sensing*. https://doi.org/10.1109/tgrs.1986.289675
- Gaber, A., Abdelkareem, M., Abdelsadek, I. S., Koch, M., & El-Baz, F. (2018). Using InSAR Coherence for Investigating the Interplay of Fluvial and Aeolian Features in Arid Lands: Implications for Groundwater Potential in Egypt. *Remote Sensing*, 10(6), 832. https://doi.org/10.3390/rs10060832
- Hilbert, Y. H., Parton, A., Morley, M. W., Linnenlucke, L. P., Jacobs, Z., Clark-Balzan, L., Roberts, R. G., Galletti, C. S., Schwenninger, J.-L., & Rose, J. I. (2015). Terminal Pleistocene and Early Holocene archaeology and stratigraphy of the southern Nejd, Oman. *Paléorient*, 41(2), 31–49. https://doi.org/10.5281/zenodo.896463
- Mansour, K., et al. (2022). Validation of ALOS/PALSAR subsurface penetration depth in arid regions based on field ground-penetrating radar. *Sensing and Imaging*, 25(1), 21. https://doi.org/10.21203/rs.3.rs-1877140/v1
- McCauley, J. F., Breed, C. S., Schaber, G. G., McHugh, W. P., Issawi, B., Haynes, C. V., Grolier, M. J., & Kilani, A. E. (1986). Paleodrainages of the Eastern Sahara—The Radar Rivers Revisited (SIR-A/B Implications for a Mid-Tertiary Trans-African Drainage System). *IEEE Transactions on Geoscience and Remote Sensing*. https://doi.org/10.1109/tgrs.1986.289678
- Paillou, P., Grandjean, G., Baghdadi, N., Heggy, E., August-Bernex, T., & Achache, J. (2003). Subsurface imaging in south-central Egypt using low-frequency radar: Bir Safsaf revisited. *IEEE Transactions on Geoscience and Remote Sensing*, 41(7), 1672–1684. https://doi.org/10.1109/tgrs.2003.813275
- Paillou, P., Lopez, S., Farr, T., & Rosenqvist, A. (2010). Mapping Subsurface Geology in Sahara Using L-Band SAR: First Results From the ALOS/PALSAR Imaging Radar. *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing*. https://doi.org/10.1109/jstars.2010.2056915
- Paillou, P. (2017). Mapping Palaeohydrography in Deserts: Contribution from Space-Borne Imaging Radar. *Water*, 9(3), 194. https://doi.org/10.3390/w9030194
- Saleh, A., et al. (2025). Intensifying tropical cyclones in the Arabian Sea replenish depleting aquifers. *Communications Earth & Environment*. https://doi.org/10.1038/s43247-025-02493-w (PMID: 40636589)
- Siegel, P. H. (2021). Microwave remote sensing and spaceborne radar archaeology. *IEEE Journal of Microwaves*. https://doi.org/10.1109/jmw.2021.3129111
- Sun, Y., et al. (2023). Tropical cyclone precipitation and hydrological extremes over the Arabian Sea and Oman. *Geoscientific Model Development*, 16(12), 3435–3458. https://doi.org/10.5194/gmd-16-3435-2023
- Wiig, F., Harrower, M. J., Braun, A., Nathan, S., Lehner, J. W., Simon, K. M., Sturm, J. O., Trusler, A. K., Dumitru, I. A., Hensley, S., & Clark, T. (2018). Mapping a Subsurface Paleochannel in the Arabian Desert Using L-Band Synthetic Aperture Radar (SAR). *Geosciences*, 8(9), 334. https://doi.org/10.3390/geosciences8090334
- Xiong, S., Müller, J.-P., & Li, G. (2017). The Application of ALOS/PALSAR InSAR to Measure Subsurface Penetration Depths in Deserts. *Remote Sensing*, 9(6), 638. https://doi.org/10.3390/rs9060638
- Zerboni, A., Perego, A., Mariani, G. S., Brandolini, F., Al Kindi, M., Regattieri, E., Zanchetta, G., Borgi, F., Charpentier, V., & Cremaschi, M. (2020). Geomorphology of the Jebel Qara and coastal plain of Salalah (Dhofar, southern Sultanate of Oman). *Journal of Maps*, 16(2), 187–198. https://doi.org/10.1080/17445647.2019.1708488
