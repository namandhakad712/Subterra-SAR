# SubTerra-SAR: Computational Discovery Plan for Buried Desert Paleochannel Mapping on Official NISAR S-Band Polarimetric SAR

## 1. Goal

We aim to discover a generalizable geophysical and machine-learning pipeline that maps **buried and shallowly covered sinuous desert paleochannels** directly from **official ISRO NISAR S-band (`3.22 GHz`, `DHNA` 37 MHz dual-pol complex covariance GCOV)** satellite radar acquisitions across arid Indian basins (the Kutch Basin and the Thar Desert / Saraswati–Ghaggar–Hakra paleodrainage system). Real-world desert SAR scenes contain pervasive look-alike confounders—anthropogenic embankment bunds, desert roads, irrigation canals (such as the Indira Gandhi Nahar Pariyojana [IGNP]), irrigated agricultural fields, mudflat step-edges, and periodic parabolic aeolian dunes—while speckle and transverse windblown sand sheets fragment genuine sinuous paleochannels into disconnected sub-kilometer pieces. Solving this requires joint polarimetric-temporal suppression of confounders alongside anisotropic, topologically coherent reconnection of buried curvilinear drainage networks that persist across independent satellite repeat passes.

---

## 2. Data and Official Provenance

All imagery in this benchmark is **100% real empirical official satellite radar data** streamed via HTTP range requests (`HTTP 206`) from the **ISRO Bhoonidhi Portal** (`NISAR_SSAR_GCOV`, `DHNA` 37 MHz dual-polarization `HH`/`HV` complex covariance products, native `10 m × 10 m` posting). Across **8 Indian desert corridors**, we acquired **21 valid `10.24 km × 10.24 km` (`1024 × 1024` at 10 m, 100% finite valid pixels)** multi-temporal subtiles spanning late monsoon (`T0`, August 2026) and post-monsoon dry seasons (`T1`, November 2026; plus an independent 12-day repeat dry acquisition `T2`, late November–December 2026, on all five Thar evaluation corridors).

| Corridor | Role | UTM EPSG | Dates (`T0` / `T1` / `T2`) | Official ISRO Bhoonidhi Granule Series |
| :--- | :--- | :---: | :--- | :--- |
| **Kutch East (`C049`)** | Supervised LOCO fold 0 (`531` pos, `4,501` bg px at 20 m) | `32642` | `2026-08-28` / `2026-11-20` / — | `NISAR_S2_PR_GCOV_{029,036}_041_A_014_3700_DHNA_A_*` |
| **Kutch West (`C596` + purged FPs `C266`/`C474`)** | Supervised LOCO fold 1 (`556` pos, `4,606` bg, `987` purged FP px at 20 m) | `32642` | `2026-08-28` / `2026-11-20` / — | `NISAR_S2_PR_GCOV_{029,036}_041_A_014_3700_DHNA_A_*` |
| **Thar Jaisalmer-NE (GPR Positive Control)** | Blind Thar evaluation (`2×` weight; Monika et al. 2022 GPR braided network) | `32642` | `2026-08-21` / `2026-11-25` / `2026-12-07` | `NISAR_S2_{PR,UR,PR}_GCOV_{028,036,037}_113_A_015_3700_DHNA_A_*` |
| **Thar Chandan–Lathi Aquifer** | Blind Thar evaluation (hyper-arid sand to irrigated aquifer transition) | `32642` | `2026-08-21` / `2026-11-25` / `2026-12-07` | `NISAR_S2_{PR,UR,PR}_GCOV_{028,036,037}_113_A_015_3700_DHNA_A_*` |
| **Thar Pugal–Ranjitpura** | Blind Thar evaluation (ultra-smooth hyper-arid sand sheet, `0.37 dB` anomaly std) | `32643` | `2026-08-26` / `2026-11-18` / `2026-11-30` | `NISAR_S2_{PR,UR,PR}_GCOV_{029,036,037}_012_A_016_3700_DHNA_A_*` |
| **Thar Khajuwala–Anupgarh** | Blind Thar evaluation (IGNP canal & irrigated cropland confounder stress test) | `32643` | `2026-08-26` / `2026-11-18` / `2026-11-30` | `NISAR_S2_{PR,UR,PR}_GCOV_{029,036,037}_012_A_016_3700_DHNA_A_*` |
| **Thar Rawatsar–Pallu** | Blind Thar evaluation (settlements, straight desert roads & paleodrainage textures) | `32643` | `2026-08-31` / `2026-11-23` / `2026-12-05` | `NISAR_S2_{PR,UR,PR}_GCOV_{029,036,037}_084_A_016_3700_DHNA_A_*` |
| **Thar Jaisalmer Core (`neg113`)** | Hard-negative dune/road false-alarm penalty tile (parabolic dunes & desert roads) | `32642` | `2026-08-21` / `2026-11-25` / — | `NISAR_S2_{PR,UR}_GCOV_{028,036}_113_A_015_3700_DHNA_A_*` |

Each 10 m complex covariance tile (`HHHH`, `HVHV`, `HHHV_real`, `HHHV_imag`) was 5×5 boxcar multilooked and 2× downsampled to **`20.0 m` pixel spacing (`512 × 512`)** to suppress single-look speckle while preserving 40–250 m paleochannel widths and keeping CPU execution fast. The packaged dataset splits strictly into two files (`24.29 MB` total):
- **`data/nisar_sband_inputs.npz` (`18.51 MB`, visible to candidates)**: `kutch_cubes` `(2, 6, 512, 512)`, `thar_eval_cubes` `(5, 6, 512, 512)`, and `hardneg_cube` `(6, 512, 512)` in `float16` (100% finite), with 6 channels `["HH_monsoon_dB", "HV_monsoon_dB", "rho_monsoon", "HH_dry1_dB", "HV_dry1_dB", "rho_dry1"]`.
- **`data/nisar_sband_eval_hidden.npz` (`5.78 MB`, loaded strictly inside the hidden scoring cell after inference)**: Kutch ground-truth masks (`kutch_pos_masks`, `kutch_bg_masks`, `kutch_fp_masks`), unseen 12-day repeat dry pass `thar_eval_t2` `(5, 3, 512, 512)` (`HH_dry2_dB`, `HV_dry2_dB`, `rho_dry2`), and UTM georeferencing metadata (`thar_eval_epsg`, `thar_eval_x0`, `thar_eval_y0`).

> **External Data Limitation (NASA L-Band)**: NASA Earthdata Login (`urs.earthdata.nasa.gov`, `NISAR_L2_GCOV_V1`) returned `HTTP 401 (invalid_credentials)` on both the existing 21-character token and the provided account login. Accordingly, dual-frequency L−S depth inversion and the Sahara Wadi Howar L-band positive control are currently **Not retrieved (NASA Earthdata Login HTTP 401)** and will be added seamlessly once a valid Earthdata JWT token is stored in Settings → Credentials.

---

## 3. What the Data Tells Us

Exploratory analysis across all eight official NISAR S-band corridors uncovered five structural and physical properties that directly shape our evaluation metric, split design, and candidate search space.

![Figure 1: Multi-temporal NISAR S-band corridor gallery across Kutch and Thar showing dry HH backscatter, HV/HH depolarization ratio, and monsoon-to-dry seasonal backscatter shift.](assets/fig1_corridor_gallery_hh_depol_seas.png)

**1. Multi-modal contrast across diverse arid landscapes (Figure 1).** Across the gallery, dry `HH` backscatter alone exhibits strong corridor-to-corridor baseline shifts—from `-15.29 dB` median in Kutch West to `-12.75 dB` in Kutch East and `-12.40 dB` in Khajuwala–Anupgarh—and dynamic range varies dramatically from high-contrast braided networks in Jaisalmer-NE (`anomHH std = 1.19 dB`) to an ultra-smooth hyper-arid sand sheet in Pugal–Ranjitpura (`anomHH std = 0.37 dB`). Meanwhile, the seasonal shift (`ΔHH_seas = HH_dry - HH_monsoon`) cleanly exposes irrigated agricultural blocks and the IGNP canal (`-5.09 dB` to `+2.02 dB` in Khajuwala–Anupgarh and `-3.09 dB` to `+2.49 dB` along the southern Lathi aquifer boundary), whereas stable buried paleochannels remain near `0 dB` seasonal drift. *Design decision*: Candidate features must apply scene-adaptive robust normalization rather than hard-coded global intensity cutoffs, and seasonal shift must act as an agricultural confounder discriminator.

![Figure 2: Polarimetric and local-contrast separation on Kutch between verified paleochannels (C049, C596), purged anthropogenic linear false positives (C266, C474), and flanking background.](assets/fig2_kutch_polarimetric_separation.png)

**2. Polarimetric physics cleanly separates paleochannels from anthropogenic linear confounders (Figure 2).** Evaluating independently curated Kutch ground-truth loci (verified `C049`/`C596` vs purged anthropogenic bunds `C266`/`C474` and flanking desert background) proves that official NISAR S-band complex covariance carries strong physical discrimination:
- **Local high-pass anomaly (`anom_HH`)**: Verified median `-2.68 dB` vs purged FP `+1.73 dB` and flanking background `-0.82 dB` (**ROC-AUC = `0.9911`**).
- **Dry `HH` and `HV` backscatter**: Verified medians `-16.57 dB` (`HH`) and `-17.80 dB` (`HV`) vs purged FPs `-11.84 dB` and `-15.00 dB` (**ROC-AUC = `0.9415`** and **`0.9285`**).
- **Cross-pol depolarization (`HV/HH`)**: Verified channels are more depolarized (median `-1.30 dB`, reaching `-0.39 dB` on `C049`) than anthropogenic bunds (`-2.73 dB`; **ROC-AUC = `0.7093`**).
- **Complex co-cross coherence (`|ρ_HH,HV|`)**: Verified paleochannels show depressed coherence (median `0.122`, below flanking background `0.134`), whereas anthropogenic linear bunds exhibit elevated coherence (`0.186`; **ROC-AUC = `0.6903`**).
- **Seasonal shift on Kutch (`dSeas_HH`)**: Non-discriminative between Kutch bunds and channels (**ROC-AUC = `0.4664`**), confirming why cross-corridor evaluation must combine Kutch anthropogenic rejection with Thar seasonal/agricultural rejection.

*Design decision*: Use Leave-One-Corridor-Out (LOCO) cross-validation between Kutch East and Kutch West so candidates cannot memorize a single corridor's `2.55 dB` background offset, and explicitly score verified-vs-purged-FP separation on Kutch West.

![Figure 3: 12-day repeat-pass radiometric stability and directional spatial power spectra across the Thar evaluation corridors.](assets/fig3_thar_temporal_stability_and_spectra.png)

**3. 12-day repeat-pass speckle floor and anisotropic dune spectra (Figure 3).** Comparing dry pass `T1` against the unseen 12-day repeat dry pass `T2` establishes the real empirical radiometric noise floor across Thar: pixel-level `|ΔHH|` MAD is `0.613 dB` (Pugal–Ranjitpura), `0.686 dB` (Jaisalmer-NE), `0.721 dB` (Chandan–Lathi), and `1.001 dB` (Khajuwala–Anupgarh), with 12-day `HH` spatial correlation `r12` spanning `0.393` (ultra-smooth Pugal sand sheet) to `0.858` (Jaisalmer-NE braided channels). Furthermore, directional power spectra expose sharp anisotropic bands from parallel parabolic aeolian dunes. *Design decision*: Hold `T2` strictly unseen during inference and use it as an independent physical reproducibility audit (`|HH_T2 - HH_T1| ≤ 0.85 dB` and two-sided flanking-shoulder prominence on `T2`), while prioritizing non-local PolSAR despeckling and directional dune notch filtering in the search directions.

![Figure 4: Blind multi-modal curvilinear paleochannel recovery across Kutch East, Kutch West, and the GPR-verified Jaisalmer-NE braided paleochannel network.](assets/fig4_multimodal_curvilinear_discovery.png)

**4. Real empirical paleochannel recovery—and the fragmentation bottleneck (Figure 4).** Even an initial exploratory multi-modal Frangi detector blindly recovered:
- **Jaisalmer-NE GPR Positive Control (`71.0459°E, 27.0438°N`)**: A `1.20 km` sinuous dark-fill reach (`SI = 1.23`, `anom = -2.15 dB`, `prom = 1.79 dB`, `HH = -13.07 dB`, `|ρ| = 0.146`) with **`100%` 12-day persistence (`p12d = 1.000`, `MAD12 = 0.61 dB`)** located just `0.8 km` from the published GPR paleochannel center (`71.050°E, 27.050°N`). Crucially, visual inspection reveals an extensive SW–NE braided paleochannel network spanning the entire 10.24 km tile—roughly 85% of which fragments below single-threshold Frangi limits!
- **Kutch East (`C049` and southern basin)**: Blindly recovered verified `C049` (`1.56 km`, `SI = 1.23`, `anom = -3.52 dB`, `prom = 2.91 dB`, `depol = -0.66 dB`, `|ρ| = 0.119`, midpoint `69.9153°E, 24.3139°N`) plus four adjacent curvilinear reaches along a southern E–W paleoshoreline/paleochannel system (`2.58 km` dark-fill at `69.8658°E, 24.2842°N`; `1.66 km` at `69.9328°E, 24.2813°N`; and two seasonal-moisture sinuous reaches of `1.93 km` and `1.22 km`).
- **Kutch West (`C596` + purged FPs)**: Rejected 100% of purged anthropogenic bunds (`C266`, `C474`) while recovering a `1.28 km` sinuous dark-fill reach (`SI = 1.43`, `anom = -2.86 dB`, `|ρ| = 0.124`, midpoint `69.6509°E, 24.2613°N`).

![Figure 5: Rawatsar–Pallu corridor and Thar Jaisalmer-Core parabolic dune hard-negative tile illustrating anthropogenic road and periodic dune false-alarm risks.](assets/fig5_rawatsar_and_round10_hardneg.png)

**5. Hard-negative dune and road stress testing (Figure 5).** Both Rawatsar–Pallu (settlements, straight desert highways, patchy irrigation) and the Jaisalmer-Core `neg113` corridor (dense parallel parabolic dune fields and desert roads) demonstrate how aggressive gap-bridging or naive hysteresis can connect interdune swales into spurious multi-kilometer linear artifacts. *Design decision*: Penalize `M_curvilinear_discovery` exponentially for predicted area fraction (`> 1.5%`) and spurious curvilinear reach length (`> 1.5 km`) on `hardneg_cube`.

---

## 4. Prior Work and Known Approaches

Subsurface microwave remote sensing of desert paleochannels is grounded in decades of SAR penetration physics and polarimetric/curvilinear image analysis:

- **SAR Subsurface Penetration & Dielectric Physics**: Foundational Mojave and Sahara studies with SEASAT, SIR-A, and SIR-C/X substantiated arid imaging depths of `0.4–2.0 m` at L-band, `0.1–0.5 m` at C-band, and `0.05–0.3 m` at X-band [cite: 11(2,9)], while multi-frequency AIRSAR studies in Arizona reached `≥ 2 m` in dry blow sand and demonstrated that shallow calcic/calcrete horizons act as subsurface volume scatterers that can reverse backscatter contrast and enhance cross-polarized (`HV`) detectability [cite: 14(7,14,33)]. Specifically for NISAR's `33°–47°` incidence geometry, Dobson dielectric modeling of L-band (`1.25 GHz`) and S-band (`3.22 GHz`) signals quantifies soil-type-dependent penetration (`0–10 cm` at S-band and `0–25 cm` at L-band under moist-to-dry transitions) and shows that penetration depth drops steeply across the first `10%` volumetric water content [cite: 16(17,25), 19(20,23)], reinforcing the importance of dry-season acquisitions (`T1`/`T2`) and surface/subsurface absorption-interference physics [cite: 21(26)].
- **GPR Validation & Fragmentation Challenge**: Field 200 MHz ground-penetrating radar (GPR) validation in the Farafra Desert confirmed tight statistical alignment between calibrated `HH` SAR lineaments and buried subsurface structures [cite: 13(4,5,8)]. Likewise, ALOS-2/PALSAR-2 paleochannel mapping demonstrated that radar detects buried alluvial channels invisible in optical imagery and DEMs, yet variable overburden thickness and limited penetration intrinsically produce **discontinuous, fragmented stream patterns** [cite: 12(3,15,34)], motivating multi-sensor/multi-channel fusion [cite: 15(11,13)].
- **Polarimetric Despeckling & Curvilinear Network Extraction (Feasible on CPU)**: Recent PolSAR despeckling combines non-local block matching with classical Lee filtering to suppress multiplicative speckle while sharply preserving linear edges and texture [cite: 24(36,46)], alongside homogeneity-level adaptive speckle suppression [cite: 23(35,47)]. Classical polarimetric SAR target pipelines integrate polarimetric despeckling, CFAR-style local contrast normalization, and geometric/polarimetric feature extraction [cite: 25(37)], while contextual gap-closing across local occlusions has been shown to substantially raise topological completeness in SAR linear-network extraction [cite: 27(40,43)]. All of these operators—non-local/anisotropic despeckling, steerable/Hessian/path-opening filters, 2D FFT spectral dune notching, geodesic gap-bridging, and regularized GBDT/LightGBM or lightweight CNN pixel/patch classifiers—execute comfortably within our 8-vCPU, 32 GB RAM offline sandbox.

---

## 5. How Candidates Will Be Scored

Candidates implement a coordinate-blind interface `SubTerraSolution(Solution)` with `fit(train_cubes, train_pos_masks, train_neg_masks)` and `predict_proba(cube) -> (512, 512) float32 in [0.0, 1.0]`. No geographic coordinates, corridor names, or hidden evaluation targets are visible to the candidate.

### Leakage Boundary and Split Design
- **Supervised Cross-Corridor CV (`Kutch LOCO`)**: Inside the hidden scoring cell, fold `0` fits exclusively on Kutch West and predicts on Kutch East; fold `1` fits exclusively on Kutch East and predicts on Kutch West. Validation masks are never passed to `fit`.
- **Blind Out-of-Region Transfer (`Thar 5 Corridors + Hard-Negative Dune Tile`)**: A fresh instance is fit on both Kutch corridors and predicts blindly on all five Thar corridors and `hardneg_cube` using only monsoon (`T0`) and dry pass 1 (`T1`). **Unseen dry repeat pass `T2` (acquired 12 days later)** is loaded strictly after all probability maps are finalized and validated.
- *Independent holdout note*: Because evolutionary selection optimizes against this composite benchmark, any future winning algorithm should additionally be verified on newly streamed NISAR frames (and NASA L-band frames once credentials are updated) outside these eight tiles as a final out-of-sample field audit.

### Composite Primary Metric (`S_discovery ∈ [0.0, 1.0]`, Maximized)
$$S_{\text{discovery}} = 0.40 \, M_{\text{kutch\_loco}} + 0.30 \, M_{\text{t2\_repro}} + 0.30 \, M_{\text{curvilinear\_discovery}}$$

1. **`M_kutch_loco` (`0.40`)**: Mean Leave-One-Corridor-Out skill across the two Kutch folds, averaging base-rate-normalized PR-AUC skill `(PR - base_rate)/(1 - base_rate)` and Gini ROC skill `max(0, 2·ROC - 1)` for verified paleochannels vs background + purged FPs, plus explicit verified-vs-purged-FP Gini ROC skill on Kutch West. Normalized so any constant or random predictor scores `0.000`.
2. **`M_t2_repro` (`0.30`)**: Weighted mean across the five Thar corridors (`2×` weight on Jaisalmer-NE GPR) evaluated on predicted masks (`p >= 0.5`) against **unseen `T2`**: geometric mean of 12-day radiometric stationarity (`|HH_T2 - HH_T1| ≤ 0.85 dB`), non-anthropogenic scattering (`HH_T2 ≤ -10.0 dB` and `|ρ_T2| ≤ 0.17`), and positive dark-trough contrast against each mask's own `80–240 m` flanking shoulder ring on unseen `T2`, gated against degenerate under- or over-painting (`0.25%–4%` area fraction).
3. **`M_curvilinear_discovery` (`0.30`)**: Predicted masks (`p >= 0.5`) are cleaned, skeletonized, and decomposed via iterative longest-path peeling into continuous sinuous reaches (`length ≥ 0.80 km`, `1.08 ≤ SI ≤ 4.0`). Each reach is verified along perpendicular transects (`±200–600 m` shoulders) strictly on **unseen `T2`** (`prom_T2 ≥ 0.85 dB`, both shoulders raised on `≥ 55%` of transects, 12-day stability `≥ 65%`, `HH_T2 ≤ -10.5 dB`, `|ρ_T2| ≤ 0.17`). Per-corridor score is `sqrt(verified_precision × (1 - exp(-verified_km / 6.0)))`, weighted across Thar corridors and multiplied by an exponential hard-negative penalty on `hardneg_cube` (`area > 1.5%` or spurious curvilinear reaches `> 1.5 km`).

### Verified Trivial vs. Validated Baseline Scores

| Detector | `S_discovery` | `M_kutch_loco` | `M_t2_repro` | `M_curvilinear_discovery` | Hard-Neg Multiplier | Runtime |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Trivial: All-Zeros | `0.000000` | `0.0000` | `0.0000` | `0.0000` | `1.0000` | `< 1 s` |
| Trivial: Constant `0.5` | `0.000000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `< 1 s` |
| Trivial: All-Ones | `0.000000` | `0.0000` | `0.0000` | `0.0000` | `0.0000` | `< 1 s` |
| Trivial: Uniform Random | `0.000955` | `0.0024` | `0.0000` | `0.0000` | `0.0000` | `< 1 s` |
| **Validated Baseline (`SubTerraSolution`)** | **`0.415373`** | **`0.5444`** | **`0.5816`** | **`0.0771`** | **`0.5054`** | **`11.54 s`** |

---

## 6. Starting Solution and Verified Blind Discoveries

The starting baseline extracts seven scene-level polarimetric and curvilinear features (`anom_HH`, `anom_HV`, smoothed `HH_dry`, depolarization `HV - HH`, smoothed `|ρ_dry|`, seasonal `|ΔHH|`, and multi-scale Frangi ridge response at `σ ∈ {1.5, 3.0, 5.0}`), fits a balanced L2-regularized logistic regression on the Kutch training fold, combines the classifier output with Frangi vesselness under soft physical gates (`HH`, `|ρ|`, `|ΔHH_seas|`, dark trough), and applies hysteresis thresholding (`0.28 / 0.50`) to bridge short speckle breaks.

In local smoke validation (`11.54 s` total runtime), this simple baseline already demonstrates real empirical discovery while exposing the exact scientific headroom for 24-hour evolutionary search:
- **Kutch LOCO**: Achieves `ROC-AUC = 0.9189` (`PR = 0.4847`) on East `C049` and `ROC-AUC = 0.9625` separating verified West `C596` from purged anthropogenic bunds (`C266`/`C474`), though West overall `PR-AUC` (`0.1654`) leaves substantial room for scene-invariant feature engineering.
- **Unseen-`T2` Blind Thar Paleochannel Recoveries (`3` reaches, `2.91 km` verified strictly on unseen `T2`)**:
  1. **Jaisalmer-NE GPR (`71.04424°E, 27.04162°N`)**: `1.25 km`, `SI = 1.17`, **`prom_T2 = +3.62 dB`**, `100%` two-sided shoulders, `82%` 12-day stability (`HH_T2 = -13.48 dB`, `|ρ_T2| = 0.148`). Only 1 of 5 candidate reaches passed verification, highlighting precision and reconnection headroom.
  2. **Chandan–Lathi Aquifer Reach 1 (`71.33892°E, 27.03125°N`)**: `0.86 km`, `SI = 1.68`, `prom_T2 = +1.34 dB`, `82%` two-sided shoulders, `82%` 12-day stability (`HH_T2 = -15.87 dB`, `|ρ_T2| = 0.132`).
  3. **Chandan–Lathi Aquifer Reach 2 (`71.34799°E, 27.02154°N`)**: `0.80 km`, `SI = 1.29`, `prom_T2 = +2.13 dB`, `100%` two-sided shoulders, `82%` 12-day stability (`HH_T2 = -16.25 dB`, `|ρ_T2| = 0.151`).
- **Clear Failure Modes Guiding Evolution**: Strong unseen-`T2` pixel-level dark-trough signals in Khajuwala–Anupgarh (`+2.95 dB` contrast, `t2_repro = 0.7152`), Rawatsar–Pallu (`+1.71 dB`, `0.6978`), and Pugal–Ranjitpura (`+1.20 dB`, `0.1238`) remain fragmented below `0.80 km` (`0` connected reaches), while naive hysteresis triggered `4.89 km` of dune-swale false positives on `hardneg_cube` (cutting `hardneg_penalty` to `0.5054`).

---

## 7. Where We Expect Improvements

Over a **Long (~24-hour)** evolutionary run, candidates can climb from `0.4154` toward `~0.80–0.90+` along five high-leverage scientific axes:
1. **Structure-Preserving PolSAR Despeckling**: Replacing Gaussian smoothing with non-local block-matching Lee filtering, anisotropic Perona–Malik diffusion, or bilateral polarimetric filtering in linear power space to beat the `0.61–1.00 dB` 12-day speckle floor and unlock sub-decibel (`0.37 dB` std) buried channels in Pugal–Ranjitpura.
2. **Explicit Two-Sided Shoulder & Path-Opening Operators**: Adding oriented cross-section trough detectors (`min(left_sh, right_sh) - core` across 8–16 angles), Meijering/Sato multi-scale neuriteness filters, and morphological path openings to reject one-sided mudflat/field edges while boosting West `C596` PR-AUC (`0.165 → 0.75+`).
3. **2D FFT Directional Dune Notch & Azimuthal Dispersion Filtering**: Identifying dominant periodic parabolic-dune wavevectors in the 2D Fourier spectrum (or local structure-tensor anisotropy) to suppress parallel aeolian swales on `hardneg_cube` (restoring `hardneg_penalty` from `0.505 → ~1.00`) without harming meandering paleochannels.
4. **Geodesic / Tensor-Voting Topological Reconnection**: Replacing isotropic hysteresis with orientation-consistent tensor voting or minimum-cost Dijkstra/fast-marching path bridging across 100–400 m dune breaks to reconnect the full braided Jaisalmer-NE GPR network and fragmented channels in Chandan–Lathi, Khajuwala–Anupgarh, and Rawatsar–Pallu.
5. **Scene-Invariant Multi-Scale Modeling**: Training regularized LightGBM or compact multi-scale patch/convolutional architectures on scene-standardized polarimetric + directional-trough + seasonal-stability features with flip/rotation augmentation and explicit calibration of `p >= 0.5`.

---

## 8. Risks and Open Questions

- **Domain shift between Kutch and hyper-arid Thar**: Kutch provides our only pixel-level supervised masks (`2` corridors), whereas Thar corridors exhibit smoother sand sheets and parabolic dunes. Overfitting flexible classifiers to Kutch absolute intensity will hurt Thar transfer; scene-relative normalization and physical priors are vital.
- **S-band vs. L-band penetration depth**: Official S-band (`3.22 GHz`) penetrates shallow dry sand and captures fine-fill/moisture-contrast paleochannels cleanly, but deeply buried (> 0.5–1.5 m) Saraswati branches under thick dune fields (such as parts of Pugal–Ranjitpura) may require L-band (`1.25 GHz`) synergy once NASA Earthdata JWT credentials are restored.
- **Unlabeled true paleochannels on Kutch**: Visual analysis (Figure 4) revealed four uncatalogued curvilinear reaches in southern Kutch East; because Kutch LOCO evaluates strictly on curated positive, flanking background, and purged FP masks, those uncatalogued reaches do not corrupt supervision.

---

## 9. Next Steps

1. **User Sign-Off**: Review this plan, the validated starter notebook (`subterra_nisar_discovery.ipynb`), and the interactive HTML validation report (`validation_report.html`).
2. **Stage & Launch Long (~24-Hour) Search**: Upon approval, stage `data/nisar_sband_inputs.npz` (`18.51 MB`) and `data/nisar_sband_eval_hidden.npz` (`5.78 MB`) into Computational Discovery storage, create the experiment, run pre-launch cloud verification, and launch the **Long (~24-hour)** evolutionary run.
3. **Optional Dual-Band L+S Upgrade**: Whenever a valid NASA Earthdata Login JWT (`eyJ...`) is added to Settings → Credentials, stream matching `NISAR_L2_GCOV_V1` L-band tiles for Wadi Howar and the 8 Indian corridors to run a follow-on dual-frequency depth-inversion discovery experiment.

## References
<!-- citation_style: ieee -->

[11] F. Wiig et al., [**Mapping a Subsurface Water Channel with X-Band and C-Band Synthetic Aperture Radar at the Iron Age Archaeological Site of ‘Uqdat al-Bakrah (Safah), Oman**](https://doi.org/10.3390/geosciences8090334), *Geosciences*, 2018. 10.3390/geosciences8090334

[12] R. Pitaloka, A. Saepuloh, and S. Sugiharto, [**Investigation of paleochannel identification using radar and optical images on placer deposits in Bangka Barat Regency, Indonesia**](https://doi.org/10.14203/risetgeotam2022.v32.1183), *RISET Geologi dan Pertambangan*, 2022. 10.14203/risetgeotam2022.v32.1183

[13] K. Mansour, M. A. Zaher, M. A. Deep, N. I. Medhat, S. M. Ebrahim, and A. A. Mohamed, [**Validation of ALOS/PALSAR subsurface penetration depth in arid regions based on field ground-penetrating radar measurements**](https://doi.org/10.21203/rs.3.rs-1877140/v1), *Sensing and Imaging*, 2022. 10.21203/rs.3.rs-1877140/v1

[14] G. G. Schaber and C. S. Breed, [**SAR studies in two Arizona deserts; sand penetration, geology, and the detection of military ordnance debris**](https://doi.org/10.3133/ofr98339), *Antarctica A Keystone in a Changing World*, 1998. 10.3133/ofr98339

[15] M. M. A. Saud, [**Using Radar and Optical Satellite Images to Delineate Paleodrainages in Desert Regions: A Case of Saudi Arabia**](https://doi.org/10.21203/rs.3.rs-3335213/v1), *Research Square*, 2023. 10.21203/rs.3.rs-3335213/v1

[16] A. Singh, G. K. Meena, S. Kumar, and K. Gaurav, [**ANALYSIS OF THE EFFECT OF INCIDENCE ANGLE AND MOISTURE CONTENT ON THE PENETRATION DEPTH OF L- AND S-BAND SAR SIGNALS INTO THE GROUND SURFACE**](https://doi.org/10.5194/isprs-annals-iv-5-197-2018), *ISPRS annals of the photogrammetry, remote sensing and spatial information sciences*, 2018. 10.5194/isprs-annals-iv-5-197-2018

[19] A. Singh, M. Niranjannaik, S. Kumar, and K. Gaurav, [**Comparison of Different Dielectric Models to Estimate Penetration Depth of L- and S-Band SAR Signals into the Ground Surface**](https://doi.org/10.3390/geographies2040045), *Geographies*, 2022. 10.3390/geographies2040045

[21] J. Daniels et al., [**Microwave remote sensing of physically buried objects in the Negev desert: Implications for subsurface Martian exploration**](https://doi.org/10.1029/2002je001868), *Journal of Geophysical Research Atmospheres*, 2003. 10.1029/2002je001868

[23] A. Shamsoddini and J. Trinder, [**IMAGE TEXTURE PRESERVATION IN SPECKLE NOISE SUPPRESSION**](https://openalex.org/W2397784525), 2010.

[24] G. Zhao, S. Zhu, and Y. Wu, [**Fully Polarimetric SAR Image Filtering by Combining Block Matching and Lee Filter**](https://doi.org/10.1109/jstars.2024.3406751), *IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing*, 2024. 10.1109/jstars.2024.3406751

[25] R. J. Dekker and A. C. V. D. Broek, [**Target detection and recognition with polarimetric SAR**](https://openalex.org/W7062237182), *Proceedings of SPIE, the International Society for Optical Engineering/Proceedings of SPIE*, 2000. 10.1117/12.391848

[27] B. Wessel, [**Automatische Extraktion von Straßen aus SAR-Bilddaten**](https://elib.dlr.de/48674/), *elib (German Aerospace Center)*, 2006.
