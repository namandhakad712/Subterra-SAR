# SUBTERRA-SAR AGENT MEMORY — CROSS-ROUND HANDOFF
> **Purpose:** durable mission memory so the next agent session can resume
> without loss. This file + the repository ARE the memory (conversation
> context does not persist). Last updated: 2026-11-30 UTC evening (round 8:
> polarity/swath/ramp/bridging surgical fixes; **5 LIVE VERIFIED CATALOG
> ENTRIES ON KUTCH**; 8 same-pass fusion candidates MC-passed; Sahara
> positive-control target live; 122/122 tests).

## 0. ROUND 15 / GEN-2 (2026-12-17) — COPERNICUS GLO-30 GATE 2 AUDIT & MULTI-MODAL 24H CD LAUNCH

| Item | Result |
|---|---|
| **1. Independent GLO-30 Gate 2 Audit of Round 14 (`R01`–`R18`)** | Co-registered 8 official Copernicus DEM GLO-30 30 m COG tiles (`N24E069`..`N29E074`) onto exact 20 m UTM grids: **17/18 reaches (`22.40 km`)** pass loose Gate 2 (`slope <= 4.0°`, `TPI_500m <= +2.5 m`) and **16/18 reaches (`21.53 km`)** pass strict valley ceilings (`slope <= 3.5°`, `TPI_500m <= +2.0 m`). All 4/4 Pugal–Ranjitpura reaches (`R10`–`R13`) sit in **-4.29 to -5.14 m** depressions; Rawatsar `R15, R17, R18` sit in **-3.43 to -3.87 m** troughs. Khajuwala `R14` (`TPI_500m = +3.08 m`) is **falsified as an elevated ridge**; Chandan–Lathi `R06` (`+2.34 m`) fails strict Gate 2. Archived in `catalog/round15_glo30_gate2_audit.csv`. |
| **2. Kutch West Domain-Shift Physics (`R14M1` Diagnosis)** | Full float64 Cohen's *d* audit proves dry-pass `HH_dry1` collapses from `d_bg = -1.993` (East `C049`) to `-0.480` (West `C596`), whereas **GLO-30 TPI-500m (`West d_bg = -1.268`, `d_fp = -2.083`; East `-0.742`)**, **monsoon HV (`-0.803` / `-2.027`)**, **monsoon HH (`-0.707` / `-2.387`)**, and **Cloude–Pottier α** remain sign-consistent across both folds. |
| **3. Zero-NaN Gen-2 Multi-Modal Dataset & Anti-Gaming CD Launch** | Built 10-channel NISAR S-band `[C2]` + GLO-30 dataset (`0` NaNs across all 11 float arrays; fixed 1-px complex NaN propagation `R15M1`; excluded swath-empty `orb041` dune orbit `R15M2`). Leak-proof, chance-corrected, worst-fold-anchored, multi-threshold (`0.40/0.50/0.60`) Gate 1+2 objective scores **`0.000000`** on trivial constant predictions and **`0.211419`** on the HistGBDT starter (`M_kutch_balanced = 0.2987`, `M_t2_continuous = 0.4017`, `M_curv_gate2 = 0.0333`, `P_hardneg = 0.9131`). Draft 24-hour CD experiment **`7260013705553772545`** is in background pre-flight verification & launch. |
| **4. Invariants & Open Caveats** | Round-9 `catalog/verified_anomalies.geojson` untouched at **6 features**; `depth_estimate_m: null` (NASA Earthdata L-band HTTP 401); Gate 1 (OSM), Gate 3 (NDVI/SWIR), and Gate 4 (VLM/GPR) remain required before catalog promotion. Handoff: `HANDOFF_ROUND15_GEN2.md`. |

## 0. ROUND 14 (2026-12-15) — NISAR S-BAND EVOLUTIONARY DISCOVERY (986 CANDIDATES, 18 UNSEEN-T2 THAR REACHES)

| Item | Result |
|---|---|
| **1. 24-hour Cloud CD Run (`experiments/1990379929065226241`)** | **986 candidates** evaluated (`762` completed, `222` failed, `2` cancelled; `260` beat starter) on 100% real ISRO Bhoonidhi NISAR S-band (`3.22 GHz`, `DHNA` dual-pol GCOV 12-day repeat) cubes across Kutch + 5 Thar corridors. Winner **Candidate 463** reached **0.622277** (+49.82% vs starter `0.415345`), deterministically replicated in cloud by **Candidate 866** (`0.622277`) and locally at **0.622206** (`Δ = 0.000071`). Winning 10-step lineage: `1 -> 14 -> 27 -> 42 -> 48 -> 92 -> 174 -> 412 -> 439 -> 463`. |
| **2. Blind Unseen-T2 Thar Breakthrough** | Strictly withheld 12-day repeat pass T2 verified **18/26 reaches (23.55 km cloud / 23.42 km local)** vs starter **3/7 (2.91 km)** — **6.0x** reaches, **8.1x** length (`M_curvilinear_discovery: 0.0771 -> 0.6272`; `M_t2_repro: 0.5816 -> 0.6853`): Jaisalmer-NE GPR `3/3` (`3.65 km`, `2.492 dB`), Chandan–Lathi `6/12` (`7.22 km`), Pugal–Ranjitpura `4/4` (`4.09 km` from 0), Khajuwala–Anupgarh `1/2` (`1.02 km` from 0), Rawatsar–Pallu `4/5` (`7.56 km` from 0). |
| **3. Hard-Negative Elimination** | Parabolic-dune / road control dropped from `1.511%` (`4.89 km`, penalty `0.5054`) to `0.323%` (`0.91 km`, penalty **`1.0000`**), completely removing the starter's 49.5% penalty. |
| **4. Production Code, Catalog & 4-Tier Memory** | Exported `src/subterra_sar/discovery/sband_evolutionary.py` (37 features + pure-NumPy fallback), archived `experiments/round14_sband_cd/` (incl. `analysis_report.html`), published 18 reaches separately in `catalog/round14_sband_verified_reaches.{geojson,csv}` (`SBAND_UNSEEN_T2_TRANSECT_VERIFIED_PENDING_GATE4`, `depth_estimate_m: null`) while keeping Round-9 `catalog/verified_anomalies.geojson` untouched at **6 features**, added 8 SHA-256-manifested figures (`round14_fig1..8`), and updated all 4 tiers of `state/memory/` (`generation: 2`, `R14M1`–`R14M3`). |
| **5. Honest Caveats (`R14M1`–`R14M3`)** | **R14M1:** Kutch Fold 1 (West) dropped `0.4579 -> 0.4013` (`PR-AUC 0.1327`, `roc_vs_fp 0.9332`). **R14M2:** Physical gates (`HH <= -10.7 dB`, `|rho| <= 0.158`) and `>3.2% -> 2.60%` truncation align with verifier bounds; 523 post-463 candidates plateaued. **R14M3:** NASA Earthdata L-band HTTP 401 (`depth_estimate_m: null`); independent DEM/optical/OSM/GPR Gate 1–4 checks on `R01`–`R18` pending. |

## 0. ROUND 8 (2026-11-30 evening) — WHAT HAPPENED (read this first)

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
