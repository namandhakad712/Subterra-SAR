# Dataset Card for `SubTerra-SAR-Bench` (`v1.0.0`)

## 1. Dataset Summary

**`SubTerra-SAR-Bench` (`v1.0.0`)** is a multi-sensor, cryptographically provenanced Earth Science benchmark for
**subsurface desert paleochannel detection, adversarial falsification, and radar confounder auditing** built on live
NASA--ISRO Synthetic Aperture Radar (**NISAR**) dual-frequency (**L-band 24 cm `NISAR_L2_GCOV_V1`** including full
`3×3` quad-polarimetric **`QPDH`**, and **S-band 9.4 cm `NISAR_SSAR_GCOV`** `DHNA`/`CRNA`), Copernicus DEM GLO-30,
2024--2026 multi-season Sentinel-2 L2A (PB05 `-0.1` BOA offset), and live OpenStreetMap infrastructure vectors.

- **Version:** `v1.0.0` (2026-12-19, frozen Round 17 checkpoint)
- **Domain:** Earth Science / Radar Remote Sensing / Desert Paleohydrology / Scientific AI Evaluation
- **Licenses:** Dataset & audit artifacts **CC-BY-4.0**; source code & tests **MIT**
- **Repository:** `https://github.com/namandhakad712/Subterra-SAR`
- **Reproducible Offline Test Suite:** **310 passed / 4 local-OSM skipped** (`outputs/pytest_report.txt`)

---

## 2. Benchmark Partitions (4 Complementary Evaluation Regimes)

### Partition A — Eastern Sahara Lower Wadi Howar Positive Control (`4/4` Buried Recovery)
- **File:** `catalog/verified_anomalies.geojson` (features `sahara_selima_wadihowar-LIVE-C1220`, `C1430`, `C1808`, `C2325`)
- **Ground Truth:** Documented buried radar-river segments (McCauley et al. 1986; Schaber et al. 1986) beneath thin (`0.5–2.0 m`) dry Selima sand.
- **Metrics:** `L = 2.668–6.801 km`, sinuosity `SI = 1.171–1.662`, mean `Δσ = 6.39–6.93 dB`, `D_vol = 0.438–0.494`, Monte Carlo `p = 9.99e-4` (`N = 1,000`), `depth_estimate_m: null` (0 online ISRO Bhoonidhi S-band granules over Wadi Howar, `HTTP 404`, rule `R17M2`).
- **Role:** Mandatory non-negotiable positive-control recall gate (`>= 4/4` segments at `p < 0.001`).

### Partition B — Great Rann of Kutch L-Only vs. Same-Date `L − S` Negative Proof
- **File:** `catalog/verified_anomalies.geojson` (features `kutch_northern_margin-LIVE-C049`, `C596`) + `outputs/figures/round15_fig1_kutch_domain_shift_polsar_dem.png`
- **Metrics:** `C049` (`2.502 km`, `SI = 1.187`) and `C596` (`2.702 km`, `SI = 1.489`) pass L-only geomorphic gates (`p = 9.99e-4`), but live same-date S-band DHNA pairing (`034_041_A_014`, 2026-10-27) yields `|L − S| ≈ 1.0 dB` (only `3.6–4.8%` in `[3.5, 9.5] dB`).
- **Role:** Proves why L-only surface mudflat/paleoshoreline detections (`L_ONLY_SURFACE_GEOMORPHIC_LS_DELTA_1DB`, `depth_estimate_m: null`) must NOT be used as ML training labels for buried sand-sheet paleochannels, and demonstrates dry-pass `HH` domain shift (`d_bg = -1.993 -> -0.480`) plus the DEM modality-leakage failure (`R15M3`).

### Partition C — Thar `R01`–`R18` Five-Gate Confounder Taxonomy (`0/18` Survivors + Live `R01`–`R09` `L − S` & `QPDH`)
- **Files:** `catalog/round16_r01_r18_full_audit.csv`, `state/gate4_visual_review.jsonl`, `catalog/round17_r01_r09_live_dualband_audit.csv`, `outputs/figures/round16_fig1_r01_r18_physical_falsification_plate.png`
- **Scope:** 18 unseen-T2 S-band ML reaches (`23.42 km` local / `23.55 km` cloud) across 5 Thar corridors (Jaisalmer-NE, Chandan–Lathi, Pugal–Ranjitpura, Khajuwala–Anupgarh, Rawatsar–Pallu).
- **Falsification Funnel:** `18 -> 12` (Gate 1 live OSM) `-> 10` (Gate 2 strict GLO-30) `-> 4` (Gate 2.5 1 km flanking GST) `-> 0` (Gate 3 2024–2026 3-yr max Sentinel-2 `NDVI = 0.186–0.768`) `-> 0/18` (Gate 4 100% 6-panel visual audit).
- **Confounder Taxonomy (18/18 visually labeled):** `8` rectangular agricultural parcels (`6` on OSM power lines/rail), `4` optically exposed white interdune clay/gypsum playas (`R10`–`R13`, `TPI = -4.29 to -5.14 m`), `4` village-edge farmland or expressway/village composites (including `2.88 km` `R16` hugging the Amritsar–Jamnagar Expressway), `1` `+3.08 m` sand mound in crops (`R14`), `1` optically visible sandy piedmont wash (`R03`).
- **Live Same-Second Dual-Band & `QPDH` Proof (`R01`–`R09`):** `0/9` inside `[3.5, 9.5] dB` (`|L − S| = 1.010–2.223 dB`, in-band fraction `0.000–0.025`), with full `3×3` `QPDH` dihedral double-bounce `α = 74.79°` (`R06`), `81.36°` (`R07`), and `76.47°` (`R09`).

### Partition D — Western Thar Sand Sea (`WT1`–`WT3`) Pure-Physics Dual-Band & `QPDH` Honest-Zero Baseline
- **Files:** `catalog/round17_western_thar_dualband_candidates.csv`, `state/round17_gate4_visual_review.jsonl`, `state/round17_dualband_record.json`, `outputs/chips/round17_western_thar/*.png`, `outputs/figures/round17_fig1_western_thar_dualband_ls_qpdh_plate.png`
- **Scope:** `1,728 km²` (`3 × 576 km²`: `WT1_shahgarh_core`, `WT2_shahgarh_ghotaru`, `WT3_sam_dhanana`), yielding `349.20 km²` strictly hyper-arid dry sand (`NDVI_max_3yr <= 0.14`, outside 150 m live OSM).
- **Baseline Outcomes:** Zero ML, zero DEM input (`R15M3`), dry-sand centered `Δσ_sub` (`R17M1`): `0` narrow-scale candidates, `0/18` broad-scale candidates passing gates (`|L − S| = 0.766–2.234 dB`, `prom_1km = -0.481 to +1.317 dB`), `0/8` Gate 4 six-panel visual survivors (`3` `LANDCOVER_STEP_EDGE`, `2` `SAND_TONGUE_NOSE_BOUNDARY`, `1` `DUNE_CREST_RIDGE`, `1` `BARCHAN_DUNE_FLANK_LOOP`, `1` `BLOWOUT_DUNE_HOLLOW_RIM`), and scale-independent `|L − S| >= 3.5 dB` connected-component spans capped at `0.12–0.45 km` (vs. `2.0 km` gate).

---

## 3. Core Column Schemas

- **`round17_r01_r09_live_dualband_audit.csv` (9 rows × 11 cols):** `reach_id`, `corridor`, `same_pass_date`, `median_abs_ls_db`, `in_band_3p5_9p5_frac`, `depth_interp`, `l_hh_med_db`, `s_hh_med_db`, `qpdh_H_med`, `qpdh_alpha_deg_med`, `qpdh_hh_vv_db_med`.
- **`round17_western_thar_dualband_candidates.csv` (18 rows × 45 cols):** `candidate_id`, `zone`, `channel_mode`, `polarity`, `centroid_lon`, `centroid_lat`, `length_km`, `sinuosity`, `mean_delta_ls_db`, `median_abs_delta_ls_db`, `in_band_frac`, `prom_delta_1km_db`, `slope_deg`, `tpi_500m`, `ndvi_dry_mean`, `ndvi_max_3yr_mean`, `temporal_same_mode_r`, `qpdh_H`, `qpdh_alpha_deg`, `mc_p_value`, `pre_gate4_pass_all`, `failing_gates`, `chip_png`, plus full Gate 1/2/2.5/3 diagnostics.

---

## 4. Binding Evaluation Rules & Intended Use

1. **Modality Firewall (`R15M3`):** Never feed Copernicus GLO-30 DEM channels into detectors evaluated on Gate 2 DEM topography.
2. **Multi-Season Optical Pre-Masking (`R16M1`):** Always use multi-year `NDVI_max_3yr <= 0.14` (never single-date dry NDVI).
3. **Dry-Sand Centering (`R17M1`):** Always center `Δσ_sub` on unmasked dry sand, not whole-scene medians.
4. **Anti-Fabrication:** Never populate `depth_estimate_m` unless a feature passes all gates inside `[3.5, 9.5] dB` on co-registered live `L − S` imagery.

---

## 5. Citation

```bibtex
@misc{subterrasar2026v1,
  author       = {Project SubTerra-SAR Research Team},
  title        = {SubTerra-SAR v1.0.0: Dual-Frequency (L/S-Band) and Full Quad-Pol NISAR Subsurface Paleochannel Discovery, Five-Gate Adversarial Falsification, and Modality-Firewall Auditing},
  year         = {2026},
  month        = dec,
  version      = {v1.0.0},
  url          = {https://github.com/namandhakad712/Subterra-SAR}
}
```
