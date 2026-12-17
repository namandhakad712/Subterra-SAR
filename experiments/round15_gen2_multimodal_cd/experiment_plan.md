# SubTerra-SAR Generation-2 Experiment Plan: Multi-Modal NISAR S-Band `[C2]` + Copernicus GLO-30 Paleochannel Discovery

## 1. Scientific Goal & Bottlenecks Solved from Round 14
Round 14 (`experiments/1990379929065226241`, 986 candidates, PR #6 on `namandhakad712/Subterra-SAR`) proved that evolutionary discovery on official ISRO Bhoonidhi NISAR S-band GCOV imagery recovers genuine, blind unseen-T2-verified desert paleochannels across all five Thar Desert corridors (`18/26` reaches, `23.55 km` vs. `2.91 km` starter). However, post-run auditing exposed three structural bottlenecks that capped further scientific breakthroughs:

1. **R14M1 — Kutch West (Fold 1, `C596`) Generalization Collapse**: While Kutch East (`C049`) rose to `0.7413`, Kutch West fell to `0.4013` (`PR-AUC = 0.1327`). Our empirical Cohen's *d* audit across all channels proves why: dry-pass `HH_dry1` drops from `d = -1.994` on Kutch East to `d = -0.480` on Kutch West, whereas **monsoon-pass `HV` (`d = -0.803`, `d_fp = -2.028`)**, **monsoon-pass `HH` (`d = -0.707`, `d_fp = -2.388`)**, **Cloude–Pottier scattering angle `α` (`d = +1.640` East / `+0.289` West)**, and **Copernicus GLO-30 500 m Topographic Position Index (`d = -1.269` vs. background, `d = -2.085` vs. bunds)** provide large, sign-consistent separation across *both* Kutch folds.
2. **R14M2 — Metric-Aligned Threshold & Truncation Gaming (523-Candidate Plateau)**: Candidate 463 mirrored the single-threshold verifier (`p >= 0.50`) and truncated predicted area to `2.60%` to avoid a hard `4%` area cliff.
3. **R14M3 — Missing Independent Topographic Falsification (Gate 2)**: An independent Copernicus GLO-30 audit of the 18 Round 14 reaches confirmed 17/18 pass (`slope <= 4.0°`, `TPI_500m <= +2.5 m`) and 16/18 pass strict valley ceilings (`slope <= 3.5°`, `TPI_500m <= +2.0 m`), with Pugal–Ranjitpura reaches sitting in −4.29 m to −5.14 m buried troughs while Khajuwala–Anupgarh `R14` (`TPI_500m = +3.08 m`) is flagged as an elevated topographic ridge.

## 2. 100% Real Multi-Modal Dataset (`0` NaNs Verified)
- **Public inputs**: `subterra_sar_gen2/data/nisar_sband_glo30_inputs.npz` (`30.87 MB`, `0` NaNs)
  - 10 co-registered channels at `20 m` UTM resolution (`512 × 512`, `10.24 × 10.24 km` per corridor):
    `HH_monsoon_dB`, `HV_monsoon_dB`, `rho_monsoon`, `alpha_monsoon_deg`, `HH_dry1_dB`, `HV_dry1_dB`, `rho_dry1`, `alpha_dry1_deg`, `dem_elev_m`, `dem_slope_deg`.
  - Corridors: 2 Kutch labeled folds (`kutch_east_c049`, `kutch_west_c596_fps`), 5 blind Thar Desert corridors (`thar_jaisalmer_ne_gpr`, `thar_chandan_lathi`, `thar_pugal_ranjitpura`, `thar_khajuwala_anupgarh`, `thar_rawatsar_pallu`), and 1 parabolic-dune/highway hard-negative control (`jaisalmer_dunes_orb113`; the second orbit `orb041` fell outside the NISAR swath with 100% NaN SAR and was excluded).
- **Hidden evaluation**: `subterra_sar_gen2/data/nisar_sband_glo30_eval_hidden.npz` (`14.57 MB`, `0` NaNs; strictly withheld from model inference)
  - Kutch ground-truth `pos`, `bg`, and `fp` (bund) masks; strictly blind unseen 12-day repeat dry-pass SAR `T2` (`HH_t2`, `HV_t2`, `rho_t2`, `alpha_t2`) across all 5 Thar corridors; Copernicus GLO-30 `slope`, `tpi500`, and `elev` grids for Gate 2 verification.

## 3. Anti-Gaming, Leak-Proof Gen-2 Objective (`S_gen2 ∈ [0, 1]`)
The mutable solution implements a strictly scene-agnostic interface:
- `fit_detector(train_cubes, pos_masks, bg_masks, fp_masks) -> model`
- `predict_cube(cube, model) -> prob_map (512, 512) float32 in [0, 1]`

The evaluator runs strict 2-fold Kutch LOCO and blind full-Kutch inference on anonymous `(10, 512, 512)` Thar and dune cubes, scoring:
$$S_{\text{gen2}} = P_{\text{hardneg}} \cdot \left(0.40\,M_{\text{kutch,bal}} + 0.25\,M_{\text{T2,cont}} + 0.35\,M_{\text{curv,G2}}\right)$$

1. **`M_kutch_balanced` (`0.40`)**: Chance-corrected skill (`0.30 * s_roc_bg + 0.50 * s_pr_bg + 0.20 * s_roc_fp`) aggregated via `0.50 * mean(f0, f1) + 0.50 * min(f0, f1)` so neither Kutch fold can be sacrificed and constant/random predictions score `0.000`.
2. **`M_t2_continuous` (`0.25`)**: Continuous top-quantile (`1%`, `2%`, `3%`) blind unseen-T2 local annulus contrast (`HH_t2`, `HV_t2`) and 12-day dual-pol stability — completely eliminating the `4%` area cliff and `2.60%` truncation hack.
3. **`M_curvilinear_gate2` (`0.35`)**: Multi-operating-point (`thr ∈ {0.40, 0.50, 0.60}`, weights `0.25/0.50/0.25`) sinuous reach extraction (`length >= 800 m`, `width ∈ [40, 360] m`, smooth area decay above `5%`) requiring **BOTH**:
   - **Gate 1 (Blind Unseen T2 SAR)**: dual-shoulder unseen `HH_t2` trough contrast (`min >= 0.45 dB`, `mean >= 0.85 dB`), `>= 65%` 12-day stability (`|HH_t2 - HH_dry1| <= 1.5 dB`), `median HH_t2 <= -10.5 dB`, `median rho_t2 <= 0.18`.
   - **Gate 2 (Copernicus GLO-30 Topography)**: `median slope <= 3.5°`, `median TPI_500m <= +2.0 m`, and cross-channel shoulder-minus-axis elevation `>= -0.25 m`.
4. **`P_hardneg` (Global Multiplier)**: Multi-threshold (`0.40, 0.50, 0.60`) false-positive area and skeleton-length penalty plus a smooth `p99 > 0.70` tail guard on the Jaisalmer parabolic-dune control (`jaisalmer_dunes_orb113`).

## 4. Diagnostic Figures & Artifacts
- `subterra_sar_gen2/assets/fig1_kutch_domain_shift_polsar_dem.png` — Kutch East vs. West Cohen's *d* across SAR, PolSAR `α`, and GLO-30 topography.
- `subterra_sar_gen2/assets/fig2_thar_r14_glo30_gate2_audit.png` — Independent Copernicus GLO-30 Gate 2 audit of Round 14 reaches `R01–R18`.
- `subterra_sar_gen2/data/r14_reaches_glo30_gate2_audit.csv` — Reach-level Gate 2 audit table.
- `subterra_sar_gen2/subterra_nisar_gen2_discovery.ipynb` — Three-section Computational Discovery notebook for the 24-hour search.
