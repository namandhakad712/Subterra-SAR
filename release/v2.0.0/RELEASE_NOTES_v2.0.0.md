# Release Notes — `SubTerra-SAR v2.0.0` (`SubTerra-SAR-Bench`)

**Release Date:** 2026-12-21  
**Tag:** `v2.0.0`  
**Verification Suite:** **326 passed / 4 local-OSM skipped** (`outputs/pytest_report.txt`)  
**Visual Proof Archive:** **112 unique proofs** (`348.3 MB` 300-DPI PNGs -> `5.28 MB` WebP thumbnails, `66.0×` lighter)

---

## Highlights of `v2.0.0`

1. **Nine Strictly Verified, Optically Invisible Buried Paleochannels (`28.634 km`):**
   - Pure-physics (`ZERO ML`, `ZERO DEM` detector input, `R15M3`) multi-scale cross-orbit L-band (`NISAR_L2_GCOV_V1` + `NISAR_L2_GUNW_V1`) campaign across **9 thin-sand desert windows (`22,028.32 km²` total; `21,065.93 km²` bare sand = `95.63%`)** in the Eastern Sahara and Rub' al Khali margins.
   - **Eastern Sahara — Central Selima Sand Sheet (`S2_Selima_CentralSheet`):** `1` reach (`S2-C863`, `3.264 km`, orthogonal beneath wind-blown sand streaks, `Gate 2.5 = PASS`, `0` OSM ways in entire 50 km window).
   - **Rub' al Khali Margin — Shisr–Dhofar Nejd Apron, Oman (`A3_Shisr_Dhofar_Apron`):** `8` dendritic reaches (`25.370 km`, `2.210–4.696 km` each, `Prom_1km = 2.63–4.51 dB`, `Temp = 1.00`, `Coh = 0.474–0.598`, `Slope = 0.21°–0.58°`, `NDVI = 0.1058–0.1126`, `MC p = 0.000999`).
   - **100% Gate 1 Geofabrik OSM PBF Verification (`OK_LOCAL_GEOFABRIK_PBF`, `9/9` windows `R11M4` bbox-verified):** All **9/9** verified paleochannels exhibit **`0.00%` overlap** at both `150 m` and `100 m` UTM buffers.
   - **100% Gate 4 Visual Verification (`33/33` chips, zero abstentions)** and **0/0** active-dune false positives (`A1`, `A4`).

2. **Transparent Scientific Erratum (`R18M2`) on Legacy `v1.0.0` Lower Wadi Howar Control:**
   - Multi-sensor + Geofabrik Sudan OSM PBF audit proved Round-9 `C1220`, `C1430`, `C1808`, and `C2325` sit on the modern Nile River channel and irrigated floodplain (`73.10%` / `69.40%` / `2.67%` / `11.36%` 150 m OSM overlap; `NDVI = 0.22–0.44`; `Coh = 0.127–0.238`).
   - Re-tagged `corroboration_tier: FALSIFIED_MODERN_NILE_FLOODPLAIN_ROUND18` in `catalog/verified_anomalies.geojson` while preserving archival Round-9 provenance fields.

3. **Production Module, Upgraded Preprint, & 112-Proof Monograph Portal:**
   - New pure-physics production module: `src/subterra_sar/discovery/multiscale_lband.py`.
   - Upgraded technical preprint (`paper/main.tex` -> `paper/main.pdf`) integrating Round 18 thin-sand discovery, three-axis falsification phase diagram, and `R18M2` erratum.
   - Upgraded interactive GitHub Pages monograph (`site/index.html` with 8-tab Evidence Explorer, `site/gallery.html` with **112** WebP proofs), `CITATION.cff` (`2.0.0`), and Generation-5 four-tier memory (`R18M1`, `R18M2`).
   - Complete archival `release/v1.0.0/` preserved intact alongside `release/v2.0.0/`.
