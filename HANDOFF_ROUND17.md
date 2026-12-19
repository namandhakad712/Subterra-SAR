# SubTerra-SAR — Round 17 Handoff & Scientific Checkpoint

- **Date (UTC):** `2026-12-19`
- **Repository:** `https://github.com/namandhakad712/Subterra-SAR`
- **Methodology:** Pure-physics, **ZERO ML**, **ZERO DEM detector input (`R15M3`)** dual-band `L − S` + full `3×3` quad-pol (`QPDH`) Cloude–Pottier `H / α` scan across `1,938 km²` of live NASA ASF (`NISAR_L2_GCOV_V1`) + ISRO Bhoonidhi (`NISAR_SSAR_GCOV`) imagery.
- **Test Suite:** **300 passed / 300 collected** (`python -m pytest -v`, plus 4 skipped local-OSM extract tests = 304 total; `outputs/pytest_report.txt`).
- **Verified Live Catalog:** `catalog/verified_anomalies.geojson` untouched at **6 Round-9 features** (`kutch_northern_margin-LIVE-C049`, `C596`, `sahara_selima_wadihowar-LIVE-C1220`, `C1430`, `C1808`, `C2325`), all `depth_estimate_m: null`.

## 1. Multi-Archive Dual-Band Census (`R17M2`)

| Target Region | Bounding Box | NASA L-Band (`NISAR_L2_GCOV_V1`) | Bhoonidhi S-Band (`NISAR_SSAR_GCOV`) | Simultaneous `L − S`? |
| --- | --- | --- | --- | --- |
| Western Thar Sand Sea | `[69.50, 26.60, 70.45, 27.85]` | 26 (`20 DHDH`, `6 QPDH`) | 219 (`129 DHNA`, `90 CRNA`) | **Yes** |
| Rub' al Khali | `[50.0, 18.0, 56.0, 23.0]` | 183 (`163 DHDH`, `20 SHSH`) | 0 (`HTTP 404 NO_RESULTS_FOUND`) | No |
| Sahara Wadi Howar | `[26.0, 16.5, 29.5, 18.0]` | 66 (`39 DHDH`, `21 NASV`, `6 SHSH`) | 0 (`HTTP 404 NO_RESULTS_FOUND`) | No |

## 2. Live Same-Second Dual-Band & QPDH Audit of Round-14 Reaches `R01`–`R09`

- Audited `R01`–`R09` (Jaisalmer-NE & Chandan–Lathi) using live same-second `113_A_015` `DHDH`/`DHNA` (2026-12-07) and full `3×3` `063_D_075` `QPDH` (2026-12-15) (`catalog/round17_r01_r09_live_dualband_audit.csv`).
- **0 / 9** reaches enter the `[3.5, 9.5] dB` dry-sand penetration band (`|L − S| = 1.010–2.223 dB`, `in_band_3p5_9p5_frac = 0.000–0.025`).
- Full `QPDH` Cloude–Pottier decomposition independently exposed strong **dihedral double-bounce** on Chandan–Lathi `R06` (`α = 74.79°`, `H = 0.550`), `R07` (`α = 81.36°`, `H = 0.344`), and `R09` (`α = 76.47°`, `H = 0.501`).

## 3. Pure-Physics Dual-Band `L − S` & QPDH Scan of Hyper-Arid Western Thar (`1,728 km²`)

- Pre-masked strictly to `NDVI_max_3yr <= 0.14` (2024–2026 Sentinel-2 L2A PB05), outside `150 m` live OSM, `L_HH <= -8.0 dB`, with dry-sand background median centering (`R17M1`, eliminating `-1.11` to `-1.82 dB` cropland bias).
- Unmasked hyper-arid dry sand: **349.20 km²** total (`WT1_shahgarh_core` 300.48 km² / 52.17%; `WT2_shahgarh_ghotaru` 16.84 km² / 2.92%; `WT3_sam_dhanana` 31.88 km² / 5.54%).
- **Scale-independent connected-component ceiling:** Maximum 8-connected bounding-box diagonal of `|Δσ_sub| >= 3.5 dB` dry-sand patches is **0.24–0.28 km** (`WT1`), **0.21–0.35 km** (`WT2`), and **0.45 km** (`WT3`) — far below the `2.0 km` paleochannel gate, with near-zero slope correlation (`|r| <= 0.017`).
- **Multi-scale mining:** Narrow-scale (`20–100 m`) mined **0** candidates `>= 1.5 km`. Broad-scale (`100–700 m`, 4 channels) evaluated **18** `WT1` candidates (`catalog/round17_western_thar_dualband_candidates.csv`): **0 / 18** passed frozen gates (`|L − S| = 0.766–2.234 dB`, `prom_1km = -0.481 to +1.317 dB`, `H = 0.809–0.970`, `α = 34.55°–55.81°`).
- **Gate 4 100% visual review (`state/round17_gate4_visual_review.jsonl`, 8/8 chips inspected with live L-band & `Δσ_sub` panels, zero abstentions):** **0 / 8** survivors (`3` `LANDCOVER_STEP_EDGE`, `2` `SAND_TONGUE_NOSE_BOUNDARY`, `1` `DUNE_CREST_RIDGE`, `1` `BARCHAN_DUNE_FLANK_LOOP`, `1` `BLOWOUT_DUNE_HOLLOW_RIM`).
- **Physical conclusion:** Active 10–30 m Western Thar mega-draa dunes exceed L-band dry-sand imaging depth (~0.8–1.6 m; skin depth 3.18 m), while positive `L − S` (`+2 to +4 dB`) maps 1-for-1 onto vegetated NNE–SSW scrub corridors.

## 4. Clean Manuscript, Audit & Artifacts

- **Rewritten Manuscript:** `paper/main.tex`, `paper/references.bib`, `paper/main.pdf` (8 pages, zero stale Round-1 boilerplate or Nubra–Shyok text, canonical `namandhakad712/Subterra-SAR` URL, Figures 1–3, Tables 1–4).
- **Publication Plate:** `outputs/figures/round17_fig1_western_thar_dualband_ls_qpdh_plate.png` (+ `.svg` + `.manifest.json`).
- **Audit & Tests:** `catalog/AUDIT_CERTIFICATE.md` (clean Section 5 + `ROUND17` block), `tests/test_round17_dualband_physics.py` (13 new tests -> **300 passed, 4 skipped**), `state/memory/` updated (`generation = 4`, rules `R17M1`–`R17M2`).

## 5. Next Physically Grounded Direction (Round 18)

- Target **thin-sand (`< 2 m`) hyper-arid (`NDVI_max_3yr <= 0.10`) sand sheets** in the Eastern Sahara (Selima–Kufrah aprons) and Rub' al Khali margins using live NASA L-band full quad-pol (`QPDH`) Cloude–Pottier `H/α`, cross-orbit descending/ascending persistence, and 12-day L-band InSAR coherence (since Bhoonidhi S-band is absent outside India), paired with GPR-anchored thin-sand Thar windows.
