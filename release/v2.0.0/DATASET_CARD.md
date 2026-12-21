# Dataset Card for `SubTerra-SAR-Bench` (`v2.0.0`)

## 1. Dataset Summary

**`SubTerra-SAR-Bench` (`v2.0.0`)** extends the `v1.0.0` adversarial falsification benchmark with **Round 18 authentic thin-sand subsurface paleochannel discoveries** built on live NASA **NISAR L-band (`24 cm`, `NISAR_L2_GCOV_V1` + `NISAR_L2_GUNW_V1`)**, ISRO Bhoonidhi S-band (`9.4 cm`, `NISAR_SSAR_GCOV`), Copernicus DEM GLO-30 (strictly evaluator-only under `R15M3`), 2024–2026 multi-season Sentinel-2 L2A (PB05 `-0.1` BOA offset), and `R11M4` bbox-verified local **Geofabrik OpenStreetMap PBF** extracts.

- **Version:** `v2.0.0` (2026-12-21, Round 18 Thin-Sand Discovery + `R18M2` Wadi Howar Erratum)
- **Domain:** Earth Science / Radar Remote Sensing / Desert Paleohydrology / Scientific AI Evaluation
- **Licenses:** Dataset & audit artifacts **CC-BY-4.0**; source code & tests **MIT**
- **Repository:** `https://github.com/namandhakad712/Subterra-SAR`
- **Reproducible Offline Test Suite:** **326 passed / 4 local-OSM skipped** (`outputs/pytest_report.txt`)

---

## 2. Benchmark Partitions (5 Complementary Evaluation Regimes)

### Partition E (NEW in `v2.0.0`) — Round 18 Authentic Thin-Sand Buried Paleochannels (`9` Verified Reaches, `28.634 km`)
- **Files:** `catalog/round18_verified_paleochannels.geojson`, `catalog/round18_target_summary.csv`, `catalog/round18_candidates_audit.csv`, `state/round18_gate4_visual_review.jsonl`, `state/round18_osm_gate1_pbf_results.json`, `outputs/chips/round18_thin_sand/*.png` (34 PNGs), `outputs/figures/round18_fig{1,2,3}_*.{png,svg}`
- **Scope:** **9 hyper-arid windows totaling `22,028.32 km²`** (**`21,065.93 km²`** bare sand = **`95.63%`**, `NDVI_max_3yr <= 0.145`; **`17,628.53 km²`** valid dual-orbit multiscale domain) across Eastern Sahara (`PC0`, `S1`–`S4`) and Rub' al Khali margins (`A1`–`A4`), ingesting `36` `NISAR_L2_GCOV_V1` + `18` `NISAR_L2_GUNW_V1` granules.
- **Verified Buried Catalog (`N = 9`, `28.634 km`):**
  - **Central Selima Sand Sheet, Eastern Sahara (`S2_Selima_CentralSheet`):** `1` reach (`S2-C863`, `3.264 km`, `29.3973°E, 20.6517°N`, cutting orthogonally beneath NNE–SSW sand streaks; `Gate 2.5 = PASS_DELTA_ABOVE_SOFT_BAND`).
  - **Shisr–Dhofar Nejd Apron, Oman (`A3_Shisr_Dhofar_Apron`):** `8` dendritic reaches (`C010`, `C178`, `C967`, `C1029`, `C1245`, `C1525`, `C1566`, `C1637`; `25.370 km`; `5` `ABSTAIN_LOW_VALID_COVERAGE` on dune-free plain + `3` `SOFT_FLAG_UNRESOLVED_KEEP_FOR_REVIEW` cleared by Gate 4).
  - **Metrics (all 9/9):** `DESC Δσ = −5.06 to −3.90 dB`, `ASC Δσ = −4.76 to −3.43 dB`, `Prom_1km = 2.63–4.51 dB`, `Temp = 1.00`, `Coh_12d = 0.447–0.598`, `Slope = 0.21°–0.58°`, `TPI_500m = −1.39 to −0.28 m`, `NDVI_max_3yr = 0.1058–0.1390`, `OSM 150m & 100m overlap = 0.00%`, `MC p = 0.000999`, `depth_estimate_m: null` (`R17M2`).
- **Active-Dune Negative Controls (`A1`, `A4`):** `0/0` false positives (`Coh = 0.102–0.158`, cross-orbit `r = −0.0592 to +0.1155`).

### Partition A (Erratum-Updated in `v2.0.0`, Rule `R18M2`) — Archival Round-9 Lower Wadi Howar (`4` Nile Floodplain FPs)
- **File:** `catalog/verified_anomalies.geojson` (`C1220`, `C1430`, `C1808`, `C2325`) + `outputs/chips/round18_thin_sand/PC0_catalog_v1_audit_overview.png`
- **Erratum (`R18M2`):** Re-tagged `corroboration_tier: FALSIFIED_MODERN_NILE_FLOODPLAIN_ROUND18` after Round-18 Sentinel-2 (`NDVI = 0.22–0.44`), 12-day `GUNW` coherence (`0.127–0.238`), and Geofabrik Sudan OSM PBF (`C1220`: `73.10%` 150 m overlap at `0.0 m` on Nile River; `C1430`: `69.40%` at `0.0 m` on farmland; `C1808`: `2.67%` / `141.0 m` residential; `C2325`: `11.36%` / `27.0 m` farmland) proved all four sit on the modern Nile corridor.

### Partitions B, C, D (Preserved Intact from `v1.0.0`)
- **Partition B (Great Rann of Kutch):** `C049` (`2.502 km`) and `C596` (`2.702 km`) L-only surface geomorphic controls (live same-date `|L − S| ≈ 1.0 dB`).
- **Partition C (Thar `R01`–`R18` Five-Gate Confounders):** `0/18` survivors (`18 → 12 OSM → 10 GLO-30 → 4 1km-GST → 0 S2-3yr-NDVI → 0 Gate-4`), `0/9` live `R01`–`R09` in `[3.5, 9.5] dB`, `QPDH α = 74.79°–81.36°` on `R06/R07/R09`.
- **Partition D (Western Thar `WT1`–`WT3` Honest Zero):** `1,728 km²` (`349.20 km²` dry sand), `0/18` broad-scale, `0/8` Gate 4, max `|Δσ_sub| >= 3.5 dB` span `0.12–0.45 km`.

---

## 3. Binding Evaluation Rules

1. **Modality Firewall (`R15M3`):** Zero DEM inputs into detectors evaluated on Gate 2 DEM topography.
2. **Multi-Season Optical Pre-Masking (`R16M1`):** Always use 3-year max Sentinel-2 PB05 NDVI (`<= 0.145` Sahara/Arabia bare quartz, `<= 0.14` Thar).
3. **Dry-Sand Centering (`R17M1`) & Archive Census (`R17M2`):** Anchor `Δσ_sub` on dry sand; keep `depth_estimate_m: null` whenever `L − S` is unavailable.
4. **Swath-Edge Erosion & Scale Matching (`R18M1`):** Erode dual-orbit footprints by `>= 1,500 m` with NaN-safe nearest-valid coarse background padding.
5. **No Blind-Gate Controls (`R18M2`):** Never accept legacy controls lacking live OSM + multi-season NDVI verification.
