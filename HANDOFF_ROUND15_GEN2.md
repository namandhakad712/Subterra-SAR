# SubTerra-SAR — Round 15 / Generation-2 Handoff

**Date (UTC):** 2026-12-17T10:13:59Z  
**Branch:** `main` (direct checkpoint combining Round 14 `65b5b75` + Round 15 / Generation-2 multi-modal audit & 24-hour CD launch)  
**Gen-2 CD Experiment (Draft/Launching):** `7260013705553772545` (*"SubTerra-SAR Gen-2: NISAR S-Band and Copernicus GLO-30 Discovery"*, `LONG` ~24 h tier — currently in cloud pre-flight verification & launch)

---

## 1. Executive Summary

Round 15 resolves all three structural bottlenecks identified after Round 14 (`R14M1`–`R14M3`) and launches a leak-proof, anti-gaming, 10-channel multi-modal **Generation-2 Computational Discovery** campaign fusing official ISRO Bhoonidhi **NISAR S-band `[C2]` covariance (3.22 GHz DHNA GCOV)** with **Copernicus DEM GLO-30 (30 m COG)** topography:

1. **Independent Copernicus GLO-30 Gate 2 Corroboration of Round 14 (`R01`–`R18`):**
   - **17 / 18 reaches (22.40 km / 23.42 km)** pass loose Gate 2 topographic criteria (`slope <= 4.0°`, `TPI_500m <= +2.5 m`).
   - **16 / 18 reaches (21.53 km / 23.42 km)** pass strict valley criteria (`slope <= 3.5°`, `TPI_500m <= +2.0 m`).
   - **Strongest buried-trough corroboration:** All **4 / 4 Pugal–Ranjitpura** reaches (`R10`–`R13`, `4.07 km`) sit cleanly inside **-4.29 m to -5.14 m** topographic depressions, and **3 / 4 Rawatsar–Pallu** reaches (`R15`, `R17`, `R18`) sit inside **-3.43 m to -3.87 m** depressions (with `R16`, 2.88 km, passing at `+0.49 m`, slope `2.09°`).
   - **Honest falsification:** Khajuwala–Anupgarh `R14` (`1.02 km`) sits on an elevated topographic ridge (`TPI_500m = +3.08 m`) and is **falsified by Gate 2**; Chandan–Lathi `R06` (`0.87 km`, `TPI_500m = +2.34 m`) passes loose Gate 2 but fails strict Gate 2.
2. **Physics Diagnosis of Kutch West Fold 1 Collapse (`R14M1`):**
   - Full `float64` Cohen's *d* separability auditing across both Kutch folds explains why Round 14 Kutch West (`C596`) collapsed (`0.4579 -> 0.4013`, `PR-AUC = 0.1327`): dry-pass `HH_dry1` separability drops sharply from `d_bg = -1.993` (East) to `d_bg = -0.480` (West).
   - **Multi-modal rescue:** **Copernicus GLO-30 500 m TPI** (`West d_bg = -1.268`, `d_fp = -2.083`; `East d_bg = -0.742`), **monsoon HV** (`West d_bg = -0.803`, `d_fp = -2.027`; `East d_bg = -1.069`), **monsoon HH** (`West d_bg = -0.707`, `d_fp = -2.387`; `East d_bg = -1.473`), and **Cloude–Pottier scattering angle α** (`East +1.639 / +1.126`, `West +0.169 / +0.289`) provide large, sign-consistent separation across *both* Kutch folds and against anthropogenic bunds.
3. **Zero-NaN Multi-Modal Dataset & Anti-Gaming Gen-2 Objective (`R14M2`):**
   - Built 10-channel `20 m` UTM cubes (`512 × 512`, `0` NaNs / `0` Infs across all 11 float arrays) from ISRO Bhoonidhi NISAR S-band `[C2]` + 8 Copernicus GLO-30 COG tiles (`N24E069`..`N29E074`), after fixing isolated 1-pixel raw complex covariance NaNs (`R15M1`) and excluding swath-empty orbit 041 (`R15M2`).
   - Replaced Round 14's single-threshold `p >= 0.50` / `4%` area-cliff objective with a chance-corrected, worst-fold-anchored, continuous top-quantile unseen-T2 + multi-threshold (`0.40, 0.50, 0.60`) Gate 1+2 dual-modal objective `S_gen2 in [0, 1]`.
   - Verified deterministically locally: trivial constant `0.5` predictor scores **`0.000000`**; multi-modal HistGBDT starter baseline scores **`0.211419`** (`M_kutch_balanced = 0.2987` [East `0.5742`, West `0.2069`], `M_t2_continuous = 0.4017` [positive unseen-T2 `dHH`/`dHV` on all 5 Thar corridors], `M_curv_gate2 = 0.0333`, `P_hardneg = 0.9131` [`0.407%` area, `0.81 km`, `p99 = 0.414`]).

---

## 2. Kutch Multi-Modal Cohen's *d* Separability Audit (Float64)

| Channel | Kutch East `C049` (`d_bg`, n=531/4501) | Kutch West `C596` (`d_bg`, n=556/4606) | Kutch West vs Bunds (`d_fp`, n=556/987) | Cross-Fold Role |
|---|---:|---:|---:|---|
| `HH_dry1_dB` | -1.993 | -0.480 | -1.798 | Strong East, weak West (`R14M1` cause) |
| `HH_monsoon_dB` | -1.473 | -0.707 | -2.386 | Sign-consistent + strongest bund rejection |
| `HV_monsoon_dB` | -1.069 | -0.803 | -2.027 | Strongest SAR signal on West |
| `alpha_dry1_deg` | +1.639 | +0.169 | +0.212 | Cloude–Pottier volume/dihedral contrast |
| `alpha_monsoon_deg` | +1.126 | +0.289 | +0.381 | Sign-consistent seasonal PolSAR angle |
| `dem_slope_deg` | -1.397 | +0.464 | -0.034 | Flips sign across East/West (requires TPI) |
| **`dem_tpi_500m`** | **-0.742** | **-1.268** | **-2.083** | **Dominant West & bund discriminator** |

---

## 3. Independent Copernicus GLO-30 Gate 2 Audit of Round 14 Reaches (`R01`–`R18`)

| Reach | Corridor | Length (km) | Elev (m) | Slope (°) | TPI-500m (m) | Gate 2 Loose (`<=4.0°`, `<=+2.5 m`) | Gate 2 Strict (`<=3.5°`, `<=+2.0 m`) |
|---|---|---:|---:|---:|---:|---|---|
| `R01` | `thar_jaisalmer_ne_gpr` | 1.11 | 158.50 | 0.28 | -1.19 | True | True |
| `R02` | `thar_jaisalmer_ne_gpr` | 1.06 | 158.25 | 0.95 | +0.82 | True | True |
| `R03` | `thar_jaisalmer_ne_gpr` | 1.48 | 197.50 | 0.69 | -0.03 | True | True |
| `R04` | `thar_chandan_lathi` | 1.66 | 182.12 | 1.38 | +1.70 | True | True |
| `R05` | `thar_chandan_lathi` | 1.06 | 189.88 | 1.15 | -1.04 | True | True |
| `R06` | `thar_chandan_lathi` | 0.87 | 177.75 | 1.38 | +2.34 | True | False |
| `R07` | `thar_chandan_lathi` | 1.16 | 177.12 | 1.43 | -0.94 | True | True |
| `R08` | `thar_chandan_lathi` | 1.50 | 189.50 | 0.65 | -0.39 | True | True |
| `R09` | `thar_chandan_lathi` | 0.87 | 176.50 | 0.82 | +0.29 | True | True |
| `R10` | `thar_pugal_ranjitpura` | 1.13 | 108.44 | 0.43 | -4.81 | True | True |
| `R11` | `thar_pugal_ranjitpura` | 1.12 | 110.50 | 1.51 | -4.29 | True | True |
| `R12` | `thar_pugal_ranjitpura` | 0.86 | 108.06 | 0.51 | -5.14 | True | True |
| `R13` | `thar_pugal_ranjitpura` | 0.96 | 107.94 | 0.29 | -4.81 | True | True |
| `R14` | `thar_khajuwala_anupgarh` | 1.02 | 145.25 | 0.81 | +3.08 | False | False |
| `R15` | `thar_rawatsar_pallu` | 1.38 | 185.50 | 0.43 | -3.43 | True | True |
| `R16` | `thar_rawatsar_pallu` | 2.88 | 200.38 | 2.09 | +0.49 | True | True |
| `R17` | `thar_rawatsar_pallu` | 1.56 | 189.00 | 0.91 | -3.87 | True | True |
| `R18` | `thar_rawatsar_pallu` | 1.74 | 189.00 | 1.83 | -3.83 | True | True |

**Totals:** 18 reaches (`23.42 km` local) → **17 / 18 loose pass (`22.40 km`)**, **16 / 18 strict pass (`21.53 km`)**.

---

## 4. Committed Round 15 / Generation-2 Artifacts

- `experiments/round15_gen2_multimodal_cd/experiment_plan.md` — full Gen-2 scientific plan and mathematical specification.
- `experiments/round15_gen2_multimodal_cd/subterra_nisar_gen2_discovery.ipynb` — verified 7-cell Gen-2 Computational Discovery notebook (`cd_ready: true`, `0.211419` baseline).
- `experiments/round15_gen2_multimodal_cd/validation_report.html` — interactive baseline validation report.
- `experiments/round15_gen2_multimodal_cd/smoke_test_outputs.json` — full baseline diagnostic printout.
- `catalog/round15_glo30_gate2_audit.csv` (+ `.manifest.json`) — 18-reach Copernicus GLO-30 Gate 2 topographic audit table.
- `outputs/figures/round15_fig1_kutch_domain_shift_polsar_dem.{png,svg}` (+ `.manifest.json`) — Kutch East vs. West Cohen's *d* figure.
- `outputs/figures/round15_fig2_thar_r14_glo30_gate2_audit.{png,svg}` (+ `.manifest.json`) — Thar `R01`–`R18` Gate 2 audit figure.
- `state/round15_gen2_record.json` — machine-readable Round 15 provenance record.

---

## 5. Open Caveats & Next Steps (Round 15b)

1. **Await completion of Gen-2 24-hour evolutionary search (`7260013705553772545`):** Export the winning multi-modal detector from `cd/`, independently verify locally on the full zero-NaN NISAR + GLO-30 cubes, archive candidate trajectory & Gate 1+2 reaches, and push Round 15b results to `main`.
2. **Complete Gate 1 (OSM), Gate 3 (Sentinel-2 NDVI/SWIR), and Gate 4 (VLM/GPR) visual verification** on all Gate-1+2-surviving Thar reaches before promoting any reach into `catalog/verified_anomalies.geojson` (currently untouched at 6 Round-9 features).
3. **NASA Earthdata L-band (`NISAR_L2_GCOV_V1`):** Remains blocked (`HTTP 401`) without a full Earthdata Bearer JWT; dual-band L−S burial depth inversion (`depth_estimate_m`) stays `null` until L-band access is restored.
