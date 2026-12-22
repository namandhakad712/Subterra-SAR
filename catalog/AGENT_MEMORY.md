# SUBTERRA-SAR AGENT MEMORY — CROSS-ROUND HANDOFF (`v3.0.0`)

> **Purpose:** Durable mission memory so any new research session resumes with zero context loss.
> **Release State:** **`v3.0.0` (`SubTerra-SAR-Bench`)** — EarthArXiv Preprint Version 2 ([DOI `10.31223/X5KV6K`](https://doi.org/10.31223/X5KV6K), `2026-12-21`, superseding `v2.0.0` and `v1.0.0`).
> **Repository & Portal:** `https://github.com/namandhakad712/Subterra-SAR` · `https://namandhakad712.github.io/Subterra-SAR/`
> **Test Suite:** **360 passed / 360 collected** (`python -m pytest -v`, plus 4 skipped local-OSM extract tests; `outputs/pytest_report.txt`).
> **Cumulative Verified Buried Catalog (Rounds 18–20b):** **22 strictly verified, optically invisible buried paleochannels (`73.814 km`)** across `catalog/round18_verified_paleochannels.geojson` (`9` reaches, `28.634 km`), `catalog/round20_oman_nejd_watershed.geojson` (`16` Oman reaches, `48.879 km` across `7` tiles = `17,133.54 km²`), and `catalog/round20_selima_s5_nasv_verified.geojson` (`5` Northern Selima `Mode 0005 NASV` reaches, `21.671 km`), all `0.00%` Geofabrik OSM PBF overlap, all `depth_estimate_m: null` (`R17M2`), and **22/22** confirmed across 11 years against 2015–2021 ALOS-2 PALSAR-2 (`r = 0.9324–0.9808`, `r_nz > r_all` on 100%).
> **Archival Round-9 Catalog:** `catalog/verified_anomalies.geojson` preserves **6 Round-9 features** (`C049`, `C596` L-only surface geomorphic; `C1220`, `C1430`, `C1808`, `C2325` formally erratum-flagged `FALSIFIED_MODERN_NILE_FLOODPLAIN_ROUND18` under `R18M2`), alongside the `v1.0.0` Western Thar honest zero (`349.20 km²` dry sand; `219` Bhoonidhi S-band vs `0` Sahara/Arabia).

## Current State — Release `v3.0.0` / Rounds 19–20b (2026-12-21)

| Component | Verified `v3.0.0` Outcome |
| --- | --- |
| **Cumulative Thin-Sand Domain (Rounds 18–20b)** | **19 unique hyper-arid windows (`46,278.52 km²` total; `41,361.96 km²` bare sand)** across Eastern Sahara (`9` windows, `21,992.34 km²`) and Arabia (`10` windows, `24,286.18 km²`); **79/79** six-panel Gate 4 chips reviewed (`33` R18 + `8` R19 + `38` R20, `0` abstentions). |
| **Verified Buried Inventory (`N = 22`, `73.814 km`)** | **6 Sahara reaches (`24.935 km`)**: `S2-C863` (`3.264 km`) + `5` Northern Selima `S5` 5 MHz `Mode 0005 NASV` reaches (`21.671 km`, including `12.880 km` `C410+C369` trunk). **16 Oman Dhofar–Nejd reaches (`48.879 km` across 7 tiles = `17,133.54 km²`)**: `8 A3` (`25.370 km`) + `2 A3E` (`7.074 km`: `C1275` + triplicate-MC10k `C2243`) + `6 A3NE` (`16.435 km`). |
| **11-Year Cross-Sensor & Novelty Audit** | **22/22** confirmed vs. 2015–2021 ALOS-2 PALSAR-2 (`r_all = 0.9324–0.9808`, median `0.9610`; `r_nz = 0.9401–0.9821`, median `0.9646`; `r_nz > r_all` on `22/22`). Conservative novelty audit: **16** newly mapped Oman extensions (`0.0%` GLO-30 D8 overlap on `9/9` R18/R19 and `6/7` R20 reaches) vs. **6** independent confirmations of known Selima drainage systems. |
| **Official HDF5 NESZ Discovery (`R20M1`)** | Over `S5`, 20 MHz `Mode 2005 DHDH` (`NESZ = -21.858 dB`, `SNR = +1.05 dB`, `0` verified) clips dark channels, whereas 5 MHz `Mode 0005 NASV` (`NESZ = -30.559 / -33.732 dB`, `SNR = +3.91 / +6.22 dB`) restores Deming slope (`0.769`, `r = 0.9437`) and unlocks `5` reaches (`21.671 km`); `K1` Kufrah replicates radiometry (`r = 0.9242`) with `0/13` false positives. |
| **Post-Cyclone Hydro-Radar Transient (`R20M2`)** | 8-epoch (`2015–2026`, `120 VALID`, `16` Oman 2016 `JAXA_MOSAIC_GAP`) audit shows Oman interfluves attenuated `-2.79 to -3.84 dB` HH / `-2.86 to -3.72 dB` HV across `2019–2021` while channel cores stayed `<= 0.59 dB`, `linci` drifted `0.0°`, and Selima drifted `< 0.36 dB` (`2020-01-15` explicitly pre-ARB01). |
| **Memory Generation & Release Assets** | `state/memory/4_evolution_generation.json` at `generation = 6` (`R20M1` resolved, `R20M2` open); **164** WebP proofs (`site/gallery.html`); `release/v3.0.0/` (`dataset_meta.yaml`, `DATASET_CARD.md`, `RELEASE_NOTES_v3.0.0.md`); EarthArXiv DOI `10.31223/X5KV6K`. |

---

## Historical Archive — Release `v2.0.0` / Round 18 (2026-12-21)

| Component | Verified `v2.0.0` Outcome |
| --- | --- |
| **Round 18 Thin-Sand Campaign Domain** | **9 hyper-arid windows (`22,028.32 km²` total; `21,065.93 km²` bare sand = `95.63%`; `17,628.53 km²` valid dual-orbit multiscale)** across Eastern Sahara (`PC0`, `S1`–`S4`) and Rub' al Khali margins (`A1`–`A4`), streaming `36 NISAR_L2_GCOV_V1` + `18 NISAR_L2_GUNW_V1` + `34` seasonal Sentinel-2 L2A PB05 mosaics + `9` GLO-30 DEM stacks + `3` official Geofabrik OSM PBF extracts (`R11M4` bbox verified `9/9`). |
| **Verified Buried Paleochannels (`N = 9`, `28.634 km`)** | Pure-physics zero-ML zero-DEM detector (`src/subterra_sar/discovery/multiscale_lband.py`, `R15M3`): **1** reach in Central Selima Sand Sheet (`S2-C863`, `3.264 km`, orthogonal to sand streaks, `Gate 2.5 = PASS`) + **8** dendritic reaches on Shisr–Dhofar Nejd Apron, Oman (`A3`, `25.370 km`, `5 ABSTAIN` on flat plain + `3 SOFT_FLAG` cleared by Gate 4). All `9/9`: `Δσ = -5.06 to -3.43 dB`, `Prom_1km = 2.63–4.51 dB`, `Temp = 1.00`, `Coh = 0.447–0.598`, `Slope = 0.21°–0.58°`, `NDVI = 0.1058–0.1390`, `OSM 150m/100m = 0.00%`, `MC p = 0.000999`. |
| **Gate 4 Visual & Active-Dune Controls** | **33/33** six-panel chips reviewed (`0` abstentions, `state/round18_gate4_visual_review.jsonl`): `7/7` frozen-20m `PC0` ASC halos rejected (`R18M1`); `26/26` multiscale chips resolved (`9` verified, `17` rejected); **0/0** active-dune false positives in `A1` and `A4` (`Coh = 0.102–0.158`, cross-orbit `r = -0.0592 to +0.1155`). |
| **Legacy Wadi Howar Erratum (`R18M2`)** | Round-9 lower Wadi Howar `C1220/C1430/C1808/C2325` formally falsified as modern Nile River/floodplain features (`OSM 150m = 73.10%/69.40%/2.67%/11.36%`, `NDVI = 0.22–0.44`, `Coh = 0.127–0.238`) and re-tagged in `catalog/verified_anomalies.geojson`. |
| **New Failure Rules & Gen-5 Memory** | `R18M1` (resolved: `1,500 m` dual-orbit swath erosion + NaN-safe `10 km` median + `80 m` multiscale detector), `R18M2` (open: legacy Wadi Howar Nile erratum). `state/memory/4_evolution_generation.json` at `generation = 5`. |

---

## Historical Archive — Release `v1.0.0` / Round 17 (2026-12-19)

| Component | Verified `v1.0.0` Outcome |
| --- | --- |
| **Verified Live Catalog** | **6 Round-9 features** untouched (`sahara_selima_wadihowar-LIVE-C1220/C1430/C1808/C2325` = 4/4 lower Wadi Howar positive control at `p = 9.99e-4`; `kutch_northern_margin-LIVE-C049/C596` = L-only surface geomorphic tier with live same-date `|L - S| ≈ 1.0 dB`). All `depth_estimate_m: null`. |
| **Multi-Archive Dual-Band Census (`R17M2`)** | Western Thar Sand Sea (`[69.50, 26.60, 70.45, 27.85]`): **26 NASA L-band** (`20 DHDH`, `6 QPDH`) + **219 online Bhoonidhi S-band** (`129 DHNA`, `90 CRNA`) -> dual-band available. Rub' al Khali (`[50.0, 18.0, 56.0, 23.0]`): **183 L-band / 0 S-band** (`HTTP 404`). Sahara Wadi Howar (`[26.0, 16.5, 29.5, 18.0]`): **66 L-band / 0 S-band** (`HTTP 404`). |
| **Thar `R01`–`R18` Physical Falsification (Rounds 16–17)** | **0 / 18** Round-14 S-band reaches survived five-gate physical auditing (`18 -> 12 OSM -> 10 GLO-30 -> 4 1km-GST -> 0 S2-3yr-NDVI -> 0 Gate-4 visual`). Live same-second `L − S` + `QPDH` audit of `R01`–`R09` independently confirmed **0 / 9** in `[3.5, 9.5] dB` (`|L - S| = 1.010–2.223 dB`) and exposed dihedral double-bounce (`α = 74.8°–81.4°`) on Chandan–Lathi `R06/R07/R09`. |
| **Western Thar Pure-Physics Dual-Band & QPDH Scan (`WT1`–`WT3`)** | **Zero ML, zero DEM detector input (`R15M3`)** across **1,728 km²** (**349.20 km²** strictly hyper-arid `NDVI_max_3yr <= 0.14` outside 150 m live OSM): **0** narrow-scale candidates, **0 / 18** broad-scale gate survivors, **0 / 8** Gate 4 six-panel visual survivors (`state/round17_gate4_visual_review.jsonl`), and max scale-independent `|L - S| >= 3.5 dB` connected-component span **0.12–0.45 km** (vs. `2.0 km` gate). Active 10–30 m mega-draa dunes exceed L-band dry-sand imaging depth (~0.8–1.6 m). |
| **Binding Failure Rules** | `R15M3` (strict DEM-to-Gate-2 modality firewall; Gen-2 `7260013705553772545` retired at 857 candidates), `R16M1` (3-yr multi-season Sentinel-2 `NDVI_max_3yr <= 0.14` pre-masking + 1 km flanking Gate 2.5), `R17M1` (dry-sand background median centering of `Δσ_sub`, eliminating `-1.11` to `-1.82 dB` cropland bias), `R17M2` (verify live Bhoonidhi S-band coverage before planning dual-band runs outside India). |
| **Release Package & Next Session** | `paper/main.pdf` (8 pages, visually verified), `release/v1.0.0/` (`SubTerra-SAR-Bench` metadata, dataset card, release notes), and `HANDOFF_ROUND18_NEW_SESSION.md` (thin-sand `< 2 m` Sahara/Arabia L-band `QPDH` + InSAR coherence campaign). |

---

## Historical Archive — Round 15 / Gen-2 (Superseded by R15M3) (2026-12-17) — COPERNICUS GLO-30 GATE 2 AUDIT & MULTI-MODAL 24H CD LAUNCH

| Item | Result |
|---|---|
| **1. Independent GLO-30 Gate 2 Audit of Round 14 (`R01`–`R18`)** | Co-registered 8 official Copernicus DEM GLO-30 30 m COG tiles (`N24E069`..`N29E074`) onto exact 20 m UTM grids: **17/18 reaches (`22.40 km`)** pass loose Gate 2 (`slope <= 4.0°`, `TPI_500m <= +2.5 m`) and **16/18 reaches (`21.53 km`)** pass strict valley ceilings (`slope <= 3.5°`, `TPI_500m <= +2.0 m`). All 4/4 Pugal–Ranjitpura reaches (`R10`–`R13`) sit in **-4.29 to -5.14 m** depressions; Rawatsar `R15, R17, R18` sit in **-3.43 to -3.87 m** troughs. Khajuwala `R14` (`TPI_500m = +3.08 m`) is **falsified as an elevated ridge**; Chandan–Lathi `R06` (`+2.34 m`) fails strict Gate 2. Archived in `catalog/round15_glo30_gate2_audit.csv`. |
| **2. Kutch West Domain-Shift Physics (`R14M1` Diagnosis)** | Full float64 Cohen's *d* audit proves dry-pass `HH_dry1` collapses from `d_bg = -1.993` (East `C049`) to `-0.480` (West `C596`), whereas **GLO-30 TPI-500m (`West d_bg = -1.268`, `d_fp = -2.083`; East `-0.742`)**, **monsoon HV (`-0.803` / `-2.027`)**, **monsoon HH (`-0.707` / `-2.387`)**, and **Cloude–Pottier α** remain sign-consistent across both folds. |
| **3. Zero-NaN Gen-2 Multi-Modal Dataset & Anti-Gaming CD Launch** | Built 10-channel NISAR S-band `[C2]` + GLO-30 dataset (`0` NaNs across all 11 float arrays; fixed 1-px complex NaN propagation `R15M1`; excluded swath-empty `orb041` dune orbit `R15M2`). Leak-proof, chance-corrected, worst-fold-anchored, multi-threshold (`0.40/0.50/0.60`) Gate 1+2 objective scores **`0.000000`** on trivial constant predictions and **`0.211419`** on the HistGBDT starter (`M_kutch_balanced = 0.2987`, `M_t2_continuous = 0.4017`, `M_curv_gate2 = 0.0333`, `P_hardneg = 0.9131`). Draft 24-hour CD experiment **`7260013705553772545`** is in background pre-flight verification & launch. |
| **4. Invariants & Open Caveats** | Round-9 `catalog/verified_anomalies.geojson` untouched at **6 features**; `depth_estimate_m: null` (NASA Earthdata L-band HTTP 401); Gate 1 (OSM), Gate 3 (NDVI/SWIR), and Gate 4 (VLM/GPR) remain required before catalog promotion. Handoff: `HANDOFF_ROUND15_GEN2.md`. |

## Historical Archive — Round 14 (Falsified 0/18 in Round 16–17) (2026-12-15) — NISAR S-BAND EVOLUTIONARY DISCOVERY (986 CANDIDATES, 18 UNSEEN-T2 THAR REACHES)

| Item | Result |
|---|---|
| **1. 24-hour Cloud CD Run (`experiments/1990379929065226241`)** | **986 candidates** evaluated (`762` completed, `222` failed, `2` cancelled; `260` beat starter) on 100% real ISRO Bhoonidhi NISAR S-band (`3.22 GHz`, `DHNA` dual-pol GCOV 12-day repeat) cubes across Kutch + 5 Thar corridors. Winner **Candidate 463** reached **0.622277** (+49.82% vs starter `0.415345`), deterministically replicated in cloud by **Candidate 866** (`0.622277`) and locally at **0.622206** (`Δ = 0.000071`). Winning 10-step lineage: `1 -> 14 -> 27 -> 42 -> 48 -> 92 -> 174 -> 412 -> 439 -> 463`. |
| **2. Blind Unseen-T2 Thar Breakthrough** | Strictly withheld 12-day repeat pass T2 verified **18/26 reaches (23.55 km cloud / 23.42 km local)** vs starter **3/7 (2.91 km)** — **6.0x** reaches, **8.1x** length (`M_curvilinear_discovery: 0.0771 -> 0.6272`; `M_t2_repro: 0.5816 -> 0.6853`): Jaisalmer-NE GPR `3/3` (`3.65 km`, `2.492 dB`), Chandan–Lathi `6/12` (`7.22 km`), Pugal–Ranjitpura `4/4` (`4.09 km` from 0), Khajuwala–Anupgarh `1/2` (`1.02 km` from 0), Rawatsar–Pallu `4/5` (`7.56 km` from 0). |
| **3. Hard-Negative Elimination** | Parabolic-dune / road control dropped from `1.511%` (`4.89 km`, penalty `0.5054`) to `0.323%` (`0.91 km`, penalty **`1.0000`**), completely removing the starter's 49.5% penalty. |
| **4. Production Code, Catalog & 4-Tier Memory** | Exported `src/subterra_sar/discovery/sband_evolutionary.py` (37 features + pure-NumPy fallback), archived `experiments/round14_sband_cd/` (incl. `analysis_report.html`), published 18 reaches separately in `catalog/round14_sband_verified_reaches.{geojson,csv}` (`SBAND_UNSEEN_T2_TRANSECT_VERIFIED_PENDING_GATE4`, `depth_estimate_m: null`) while keeping Round-9 `catalog/verified_anomalies.geojson` untouched at **6 features**, added 8 SHA-256-manifested figures (`round14_fig1..8`), and updated all 4 tiers of `state/memory/` (`generation: 2`, `R14M1`–`R14M3`). |
| **5. Honest Caveats (`R14M1`–`R14M3`)** | **R14M1:** Kutch Fold 1 (West) dropped `0.4579 -> 0.4013` (`PR-AUC 0.1327`, `roc_vs_fp 0.9332`). **R14M2:** Physical gates (`HH <= -10.7 dB`, `|rho| <= 0.158`) and `>3.2% -> 2.60%` truncation align with verifier bounds; 523 post-463 candidates plateaued. **R14M3:** NASA Earthdata L-band HTTP 401 (`depth_estimate_m: null`); independent DEM/optical/OSM/GPR Gate 1–4 checks on `R01`–`R18` pending. |

## Historical Archive — Round 8 (2026-11-30 evening) — WHAT HAPPENED (read this first)

User's surgical fix directive (visual audit: ~50 km sinuous channel visible
in Thar L-HH panel (a) + Kutch panel (a) but Agents 3/4 reported 0):

| Item | Result |
|---|---|
| **1. Polarity fix (McCauley 1986 RR-1/RR-2)** | `two_sided_delta_sigma_sub_db` = 10log10(Span_L) − 10log10(Span_S); Span_L = HHHH+2HVHV(+VVVV), Span_S = RHRH+RVRV (CRNA compact trace; subtiles now save RVRV/VV). Both signs hunted at \|Δ\|>3.5 dB (+ RR-2 calcrete under smooth sand; − RR-1 smooth fill under rough surface). L-only fallback: `two_sided_local_contrast_db` = \|L_HH_dB − local median (2.5 km)\|. `two_sided_anomaly_score` = Z(\|Δ\|)·I(\|Δ\|>thr)·(1+Z(D_vol)). D_vol plates p2–p98 (0.35 hard clip removed). TDD: tests/test_polarity_two_sided.py (9) |
| **2. Swath/ramp fix** | `erode_valid_mask` (500 m disk) + `robust_zscore(x, mask)` + Frangi percentile threshold inside valid_mask (run_detection `valid_mask` param); Kutch `range_ramp_detrend` (degree-1 masked 2-D poly) via targets.yaml `detrend_range_ramp: true` |
| **3. Same-pass S fusion** | tools/ls_delta_sigma.py `--pair 033\|034` (Span-based, live Gate 2.5 from the round-7 GLO-30 field). 033 pair (2026-10-23 DHDH+CRNA): 167 raw → 0 cands (4.07% px > +3.5 dB, honest no-detection). **034 pair (2026-11-04 QPDH+CRNA, same second): 278 raw → 8 cands, ALL 8 pass every gate incl. live Gate 2.5 — RR-2 bright +17.4..+18.9 dB, 2.0–7.5 km, widths 55–71 m — MC p=0.001 (attainable min, z 10.7–14.7) ALL 8** (scripts/fusion_mc_check.py). Temporal NOT established (033 map 12 d earlier found 0 ≥2 km; cross-product-type QPDH-2005 vs DHDH-4005 caveat) → honestly UNVERIFIED, NOT cataloged |
| **4. Bridging + Gate 2.5** | `_bridge_collinear_components`: nearest endpoints ≤250 m + bridge vector within 20° of BOTH endpoints' outward BFS-farthest bearings → union + bridge pixels drawn into mask/skel, BEFORE the 1.5/2.0 km filters (TDD 5 tests incl. masked-percentile regression). Gate 2.5 LIVE: rejected 3 Kutch candidates as interdune corridors on the real GLO-30 field |
| **5. Sahara positive control** | targets.yaml: ladakh_shyok_fan REPLACED by sahara_selima_wadihowar (Wadi Howar radar river, bbox [29,15.6,32,17.2], subwindow 30.5,16.4; 46 real NISAR granules over bbox via CMR). First scan (L2 151_D_080 DHDH 2026-10-22, 50×50 km): 131 raw → 0 cands — honest: recovery NOT yet achieved (window/date placement needs iterating; no temporal pair that date) |
| **FIRST LIVE VERIFIED CATALOG ENTRIES** | Final Kutch run (run 46476367533, head 3ee5537): **326 raw → 16 cands → 9 gate survivors → 5 VERIFIED** — MC p=0.000999 (attainable min) + temporal overlap 0.85–1.00 + sign agreement 1.0 on the real 24-day pair (041_A_014 2026-10-27/11-08). Verified: 2.2–5.8 km, SI 1.02–1.26, widths 45–161 m, western Rann margin (69.58–69.90E, 24.20–24.33N). catalog/verified_anomalies.geojson (5 features) |
| **3 calibration bugs found + fixed on the way** | (1) two-sided L-only score NEEDS the I(\|Δ\|>thr) indicator (else the strictly-positive \|contrast\| background inflates the MC null → false rejections); (2) MC decision = composite-score MC only (separate D_vol MC double-counts + invalid null in broadly-rough scenes); (3) indicator threshold = max(3.5 dB, scene p97 of \|local contrast\|) — fixed 3.5 dB gates too much area on rough scenes (Kutch) leaving MC powerless; (4) GLO-30 field now builds over the SCANNED SUBWINDOW not the full bbox (the Sahara 3°×1.6° bbox OOM-killed 3 Actions runners + the sandbox) |
| Tests | **122/122** green, both styles; CI green on every pushed head |

## 1. HISTORY (condensed; full detail in git log + docs/)

- Rounds 1-5 + live round (2026-11-29): repo, TDD-first, synthetic
  validation (MC p=9.99e-4, 1.8 m depth recovered), 3-target live scans
  (honest 0s), catalog + plates + LaTeX preprint; lit review 31 refs;
  URS-blackhole diagnosis + EDL bearer route.
- Round 6 (2026-11-30): Bhoonidhi S-band census (31/31 Online); same-pass
  L+S pairs; course-informed subwindow (70.30,27.20, Kar 2020); pages site.
- Round 7 (2026-11-30 pm): compact-pol reader (RHRH→HH...); first
  same-pass L/S delta (co-pol version); Gate 2.5 implemented + GLO-30
  ingestion (flat bucket keys!) + real field (crest mode 20.25°, 3.8 km);
  S-band prior re-estimate (−13.57 dB real scene median).

## 2. EXACT BLOCKERS / OPEN SCIENCE

1. **The 8 Thar same-pass fusion candidates need temporal corroboration**:
   rebuild the 033-pair delta at the 034 skeletons (pixel level; the
   033-pair field npz is NOT persisted — persist it in stage_delta or
   rerun scripts/fusion_mc_check-style rebuild), or wait for the 035 pair
   (2026-11-16, L2 035_164_D_075 DHDH + no S2 035 CRNA exists — check the
   census; else pair 034 vs 035 L-only persistence).
2. **Sahara positive control not yet recovered**: iterate the window over
   the DOCUMENTED Wadi Howar radar-river reaches (McCauley 1986; Schaber
   1986 — check docs/literature_review.md for reach coordinates) + find a
   temporal-pair date. The GLO-30 subwindow fix makes runner scans safe
   now.
3. Kutch verified depth estimates: withheld (L-only, no S-band granule on
   041_A_014 — Bhoonidhi census covers the Thar AOI only; extend the
   census bbox to Kutch for S-band).
4. Gate 3 NDVI still UNAVAILABLE (CDSE OAuth); Gate 4 VLM surrogate.

## 3. WHAT THE NEXT AGENT MUST DO (in order)

1. **Temporal check for the 8 fusion candidates** (see §2.1) — if
   overlap + sign agreement hold, they become the catalog's first
   RR-2 calcrete entries with depth estimates (|Δ|×3.18/17.37).
2. **Sahara window iteration** (§2.2) — the positive-control recovery is
   the chain's end-to-end validation.
3. Extend the Bhoonidhi S-band census to the Kutch bbox; same-pass
   L/S fusion for the 5 verified Kutch entries → depth estimates.
4. Push protocol: token at /home/z/my-project/.ghtoken (push via
   `git -c http.extraheader="AUTHORIZATION: basic $(printf
   'x-access-token:%s' $PAT | base64 -w0)"`; credential-helper route
   DEAD). Value-scan all commits before every push. ci green (122/122).
5. Rotate ALL secrets at mission end (PAT + EDL JWT + Bhoonidhi creds were
   pasted in chat).

## 4. KEY PATHS

- Repo: /home/z/my-project/subterra-sar/ (GitHub main = last pushed head)
- **Verified catalog: catalog/verified_anomalies.geojson (5 Kutch features)**
- Round-8 records: manifest round8 key (state/run_manifest.json); fusion:
  state/ls_delta_round7_{033,034}pair.json + state/ls_delta_round8_
  034pair_mc.json; cert section: catalog/AUDIT_CERTIFICATE.md "## 1d"
- r8 live scan artifacts: runs 46474108929 (thar), 46476367533 (kutch
  final, the 5 verified), sahara local (data/interim/sahara_*_ingest.npz)
- Plates r8: outputs/figures/{thar,kutch}_live_r8_* +
  thar_course_ls_samepass_{033,034}_delta_plate_300dpi.png
- S subtiles (with VV now): data/bhoonidhi/ (033+034 CRNA + 036 DHNA)
- docs/round8_surgical_fixes.md (full directive execution record)

## 5. TECHNICAL NOTES / GOTCHAS (R8 additions; older in git history)

- The two-sided score NEEDS its indicator; thresholds must be
  scene-adaptive (max(3.5 dB, p97)) or the MC null loses power on rough
  scenes. MC decision = composite score only.
- `subterra_sar.cli scan` per-target runs do NOT rewrite
  catalog/verified_anomalies.geojson (only Orchestrator.run does) —
  rebuild it from the manifest after artifact merges.
- Local `cli scan` OVERWRITES state/run_manifest.json with only its own
  target (Orchestrator._finalize) — re-merge other targets from artifacts
  after local runs.
- GLO-30 field: build over the SCANNED SUBWINDOW only (full-bbox builds
  OOM: Sahara 60 M px × 4 GST scales).
- Actions runners die with "shutdown signal" on OOM (3 Sahara runs) —
  looks like infra flakiness, is OOM.
- np.gradient rows point SOUTH (negate!); rasterio rows north-up;
  MultiEdit not always atomic — verify each edit; bash `&& chain &`
  backgrounds the WHOLE chain (killed when the call returns).
- Sandbox 10-min per-call cap: use --stage ingest / --stage science splits
  + nohup background + poll; /tmp can recycle mid-session (keep artifacts
  under /home/z/).

## 6. GITHUB STATE

- main = 3ee5537+ (round-8 fixes pushed: 667680c indicator, 4770aba MC
  decision, 3ee5537 scene-adaptive indicator, dcdc9dd GLO-30 subwindow);
  final round-8 records commit (catalog 5 features + manifest round8 +
  cert 1d + site + memory + r8 plates) IN FLIGHT at save time.
- Workflows: ci (green every head), live_scan.yml (glo30_field default
  true), bhoonidhi_sband.yml, pages.yml. Site redeployed per push.
- Secrets on repo: EARTHDATA_{USERNAME,PASSWORD,TOKEN}, BHOO_{USERNAME,
  PASSWORD}. PAT expires 2027-01-28; rotate at mission end.

## 7. MISSION INVARIANTS (still binding)

Zero fabrication / 100% provenance; adversarial falsification before any
catalog entry (gates + MC + REAL temporal persistence); honest
no-detection/UNVERIFIED records; sidecar manifests with
UTC+SHA-256+seed+EPSG+software hash on every artifact.

## Round 16 — Full Physical Falsification Audit (`R01`–`R18`: 0/18 Survivors) & Modality Firewall (`R15M3`)

- **Date (UTC):** 2026-12-19T09:51:12Z
- **Gen-2 ML Search Retired (`R15M3`):** Halted experiment `7260013705553772545` at 857 candidates because `dem_elev_m`/`dem_slope_deg` were fed into `predict_cube` while 35% of fitness scored on GLO-30 slope/TPI. Binding rule: **SAR-only inputs whenever Gate 2 evaluates on DEM.**
- **Full 5-Gate Audit (`catalog/round16_r01_r18_full_audit.csv`, `state/gate4_visual_review.jsonl`):** Funnel `18 -> 12 (Gate 1 OSM) -> 10 (Gate 2 GLO-30) -> 4 (Gate 2.5 1 km flanking interdune) -> 0 (Gate 3 2024–2026 3-year max NDVI < 0.18) -> 0 (Gate 4 18/18 multimodal 10 m RGB visual inspection, zero abstentions)`.
- **Key Failure Mechanisms (`R16M1`):** 8/18 agricultural parcels (6 overlapping OSM power lines or railway), 4/18 optically exposed white/gray interdune clay/gypsum playas in Pugal–Ranjitpura (`R10`–`R13`), 4/18 village-edge interdune farmland troughs or expressway/village composites in Rawatsar–Pallu (`R15`–`R18`), 1/18 `+3.08 m` sand mound in irrigated crops (`R14`), 1/18 optically visible sandy piedmont wash (`R03`, `NDVI_max_3yr=0.30`).
- **L-Band Readiness:** 50 live `NISAR_L2_GCOV_V1` granules indexed via zero-auth NASA CMR across all 5 Thar corridors; streaming requires a full Earthdata Bearer JWT (`HTTP 401`, current token `len=21`).
- **Frozen Verified Catalog:** Round-9 `catalog/verified_anomalies.geojson` untouched at 6 features (`depth_estimate_m: null`).
