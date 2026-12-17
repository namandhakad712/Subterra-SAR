# SubTerra-SAR

Dual-frequency (L-band 24 cm + S-band 9.4 cm) **NISAR subsurface paleochannel
discovery** with adversarial falsification, 100%-provenance auditing, and a
deterministic multi-agent orchestration pipeline.

> **Mission status (updated 2026-12-17, ROUND 15 / GENERATION-2 — INDEPENDENT COPERNICUS GLO-30 GATE 2 AUDIT + MULTI-MODAL 24H CD LAUNCH):**
> independent **Copernicus DEM GLO-30 (30 m COG)** topographic auditing of all 18
> Round-14 Thar Desert reaches (`catalog/round15_glo30_gate2_audit.csv`)
> corroborated **17/18 reaches (22.40 km)** under loose Gate 2 (`slope <= 4.0°`,
> `TPI_500m <= +2.5 m`) and **16/18 reaches (21.53 km)** under strict valley
> ceilings (`slope <= 3.5°`, `TPI_500m <= +2.0 m`): all **4/4 Pugal–Ranjitpura**
> reaches (`R10`–`R13`) lie in **-4.29 m to -5.14 m** depressions and **3/4
> Rawatsar–Pallu** reaches (`R15, R17, R18`) sit in **-3.43 m to -3.87 m**
> troughs, while **Khajuwala–Anupgarh `R14`** (`TPI_500m = +3.08 m`) is honestly
> falsified as an elevated ridge and `R06` (`+2.34 m`) fails strict Gate 2.
> Full float64 Cohen's *d* diagnostics on Kutch (`outputs/figures/round15_fig1_kutch_domain_shift_polsar_dem.png`)
> pinpointed why Round-14 Kutch West (`C596`) collapsed (`HH_dry1 d_bg: -1.993 -> -0.480`)
> and proved that **GLO-30 500 m TPI (`d_bg = -1.268`, `d_fp = -2.083`)**,
> **monsoon HV (`-0.803` / `-2.027`)**, **monsoon HH (`-0.707` / `-2.387`)**, and
> **Cloude–Pottier scattering angle α** restore sign-consistent cross-fold
> separation. A zero-NaN 10-channel NISAR S-band `[C2]` + GLO-30 dataset and an
> anti-gaming, worst-fold-anchored, multi-threshold (`0.40/0.50/0.60`) Gate 1+2
> Computational Discovery experiment (`experiments/round15_gen2_multimodal_cd/`,
> starter baseline **`0.211419`** vs. **`0.000000`** trivial constant; draft ID
> `7260013705553772545`) is now in 24-hour cloud verification & launch.
> Round-9 `catalog/verified_anomalies.geojson` remains untouched at **6 features**
> (`depth_estimate_m: null` pending NASA Earthdata L-band JWT). Full handoff:
> `HANDOFF_ROUND15_GEN2.md`.
>
> **Mission status (updated 2026-12-15, ROUND 14 — NISAR S-BAND EVOLUTIONARY DISCOVERY, 986 CANDIDATES, 18 UNSEEN-T2 THAR REACHES / 23.55 KM):**
> a 24-hour Computational Discovery evolutionary search (`experiments/1990379929065226241`,
> **986 candidates** evaluated on official ISRO Bhoonidhi NISAR S-band `3.22 GHz`
> `DHNA` dual-pol GCOV 12-day repeat cubes across Kutch and all five Thar Desert
> corridors) produced **Candidate 463** (`src/subterra_sar/discovery/sband_evolutionary.py`),
> raising the composite discovery score from **0.415345** (starter) to **0.622277**
> (**+49.82%**; deterministically replicated in the cloud by Candidate 866 at
> `0.622277` and locally at **0.622206**, Δ = `0.000071`). On strictly withheld
> unseen 12-day repeat-pass (T2) transect audits (`>= 0.85 dB` dual-shoulder
> prominence, `>= 65%` stability, `HH <= -10.5 dB`, `|rho| <= 0.17`), blind
> verified paleochannel discoveries jumped **6.0x in reaches** (`3/7 -> 18/26`)
> and **8.1x in length** (`2.91 km -> 23.55 km` cloud / `23.42 km` local) across
> all five Thar corridors — breaking open sub-dB corridors where the starter found
> 0 km (Rawatsar–Pallu `4/5`, `7.56 km`; Pugal–Ranjitpura `4/4`, `4.09 km`;
> Khajuwala–Anupgarh `1/2`, `1.02 km`; Jaisalmer-NE GPR anchor `3/3`, `3.65 km`;
> Chandan–Lathi `6/12`, `7.22 km`) while eliminating the parabolic-dune / road
> hard-negative penalty (`1.511%` / `4.89 km`, multiplier `0.5054` -> `0.323%` /
> `0.91 km`, multiplier **`1.0000`**). **Tiered honesty preserved:** Round-9's
> Gate 1–4 + MC catalog (`catalog/verified_anomalies.geojson`, **6 features**) is
> untouched; Round-14's 18 reaches (`R01`–`R18`) live separately in
> `catalog/round14_sband_verified_reaches.geojson` as
> `SBAND_UNSEEN_T2_TRANSECT_VERIFIED_PENDING_GATE4` with `depth_estimate_m: null`.
> Open caveats (`R14M1`–`R14M3`): Kutch Fold 1 (West) dropped (`0.4579 -> 0.4013`,
> `PR-AUC = 0.1327`); Candidate 463's physical gates and `2.60%` truncation
> guardrail align with verifier bounds followed by a 523-candidate plateau; NASA
> Earthdata L-band (`NISAR_L2_GCOV_V1`) remains excluded due to HTTP 401;
> independent SRTM/TanDEM-X DEM, optical, OSM, and GPR Gate 1–4 audits on
> `R01`–`R18` are pending. Full handoff: `HANDOFF_ROUND14.md`; interactive search
> report: `experiments/round14_sband_cd/analysis_report.html`.
>
> **Mission status (updated 2026-12-05, ROUND 13 - CROSS-FRAME CO-REGISTRATION):**
> rounds 10-12 required an L and an S product to come from the *same frame*, which
> discarded Target A's only same-pass acquisition. Round 13 replaces that with a
> **ground-grid** requirement: `coreg.py` warps either product onto one common UTM
> grid with rasterio/GDAL (NaN-aware, normalized, so a missing pixel never becomes
> 0 dB) and reports the shared-channel coverage (9 tests). Target A's same-pass
> date (2026-11-13) was then **fused across frames** after freeing the round-12
> granule: **189 raw components -> 0 candidates**, with local OSM, GLO-30 slope,
> 3-year NDVI and precipitation all OK. Its L-only same-mode pair `063_D_075`
> 2026-11-09 to 2026-11-21 yields **421 -> 0** and **397 -> 2** candidates, so
> persistence at >= 0.70 is **0**. The two Kar-2020 reaches (Pugal-Ranjitpura,
> Rawatsar-Pallu) are censused with three usable same-mode L+S pairs each but
> remain **disk-blocked**: ~5 GB free against ~12.6 GB per DHNA granule.
> The audit certificate's stale round-6 `Credentials: ABSENT` /
> `BLOCKED_NO_CREDENTIALS` header is gone, replaced by the current credential
> state and the exact test count. Catalog unchanged at **6 features**, depths
> `null` (`R13M1`, `R13M2`).
>
> **Mission status (updated 2026-12-03, ROUND 12 — PROMINENCE GATE VALIDATED AT 1 km):**
> round 12 replaced the broken step-edge guards with a **1-D normal-profile
> prominence gate** (each 50 m station must beat BOTH shoulders by >= 2.5 dB,
> which tolerates asymmetric banks and cannot pass a monotonic step edge). It
> passed a **two-sided calibration at a 1 km shoulder offset**: Wadi Howar
> recovers **4/4** at p < 0.001 and the 8 round-10 step-edge loci are rejected
> **8/8**. The specified **160 m** offset is falsified — the control's field is
> smoothed by a 2.5 km local median, so 160 m shoulders still sit inside the
> anomaly (0/4 recovered, prominence 0.03-1.4 dB) (R12M1). Temporal
> persistence is **decoupled** from S-band penetration: NISAR's repeat cycle is
> 12 days, so a 12- or 24-day same-mode L pair at >= 0.70 overlap carries
> persistence while a single co-registered S-band granule in the 3.5-9.5 dB band
> carries the depth (R12M2, superseding R11M9). Target A
> (Jaisalmer–Chandan–Lathi) has **no same-mode L+S pair** in the window; Target
> B (Bikaner–Kolayat) was scanned on **both dates of its 12-day same-mode
> pair** (2026-11-06 ↔ 2026-11-18, S-band on both — 153 and 140 raw
> components) with the full gate chain and the prominence gate enabled:
> **0 candidates on either date**, so persistence at ≥ 0.70 overlap is **0**
> and the gate never fired (R12M3). An L-only cross-check agrees (1
> candidate on 11-06, 0 on 11-18). The Kutch features now carry
> corroboration_tier = L_ONLY_SURFACE_GEOMORPHIC_LS_DELTA_1DB, separating an
> L-only surface detection from a dual-band subsurface one. Catalog stays at
> **6 features**, every depth 
ull.
>
> **Mission status (updated 2026-12-02, ROUND 11 — CONFOUND GUARDS
> FALSIFIED, GATE 1 LOCALISED):** round 11 built the R10M18 mesoscale
> high-pass (800 m) and three deterministic guards (skeleton barb pruning,
> bilateral shoulder symmetry at ±160 m, closed-depression aspect) and then
> tested them against the **frozen Wadi Howar positive control** before using
> them: the round-9 chain recovers **4/4** documented segments at p < 0.001,
> the 800 m high-pass **1/4**, the full guard set **0/4**, the 4 km variant
> **2/4**, and shoulder+aspect alone **2/4**. Every operator is therefore
> **rejected** and ships disabled (opt-in flags only) — a real buried channel
> and the round-10 step-edge artefacts are not separable by these
> frequency/geometry operators at the frozen thresholds (`R11M1`-`R11M3`).
> The other upgrade is accepted: **Gate 1 now runs locally and
> deterministically** from Geofabrik extracts with a per-query coverage check,
> returning **233 OSM lines** (127 roads, 99 canals, 6 barriers, 1 pipeline)
> for the Thar window where round 10 had none — and the extract's coverage
> bug (western-zone ends at 25.45 N) is now a loud `BBOX_OUTSIDE_EXTRACT`
> rather than a false clean pass (`R11M4`). Priority 1 reproduced the round-10
> funnel exactly (295 raw → 11 → 3 Gate-3 rejections → 8 screened) and the 8
> survivors are **geometrically identical** (IoU 0.991-1.0) to the 8 chips
> already rejected in the six-panel review, so 100% of survivors are visually
> covered. **Control B could not run**: the same-pass 034 CRNA granule returns
> a **zero-column** subtile at the published GPR target (71.05E) — no S-band
> coverage. The cadence census settles the temporal question: no same-mode
> L+S pair exists for `164_D_075` (no S-band on the 035 date) or `113_A_015`
> (single L granule, and its footprint does not even contain the Saraswati
> box); frame `084_A_016` was the census's candidate for that corridor, but
> streaming its L subtile returns **0.0 valid pixels** on both dates — a CMR
> footprint intersection is not an acquisition (`R11M5`). Frame `012_A_016`
> **does** image the corridor (1.0 valid on 2026-10-25/11-06/11-18), and the
> pair was **executed**: same-mode DHDH 2026-11-06 ↔ 2026-11-18, S-band DHNA on
> both dates (12.6 GB granule, fetched with one re-authenticated resume —
> `R11M6` — and Content-Range-validated appends, `R11M8`), gates 1/2/2.5/3 all
> populated with **0 incomplete inputs**, **173 → 0** and **209 → 0**
> candidates, so nothing persists in either direction
> (`state/round11_sweep.json`). The corridor is a real thin-sand target with a
> real same-mode L+S pair and simply yields no in-band sinuous structure at
> these thresholds. The `thar_jaisalmer_corridor` was probed rather than
> assumed: `063_D_075` covers it on three DHDH dates (12/24-day same-mode L
> pairs) but returns no same-date S-band granule, while `113_A_015` has the
> same-pass S-band (2026-11-13) yet only **one** L date — so no same-mode L+S
> persistence pair exists there and the corridor was not padded with a
> single-date scan. A final cadence cross-check settles the directive's 24-day
> requirement: over the Saraswati box only `012_A_016` has both coverage and
> same-date S-band, and its covered dates are **12 days** apart — the 24-day
> combination lacks an S-band granule on 2026-10-25, and the frames that do
> have 24-day L pairs (`063_D_074`, `135_D_074`) have no same-date S-band at
> all (`R11M9`). The catalog stays at **6 features**, all depths null.
>
> **Mission status (updated 2026-12-01, ROUND 10 — LOCAL DUAL-BAND
> VALIDATION):** Priority 1 executed the **same-pass L+S fusion on Thar
> 164_D_075** (L2 `034_164_D_075` QPDH + S2 `034_164_D_075` CRNA, both
> 2026-11-04T14:05:21Z) under the round-9 dry-sand band-pass
> (`|Δ| ≤ 9.5 dB`, `L-HH ≤ -8.0 dB`), which rejected **0.07937** of the
> eroded-valid pixels. Funnel: **286 raw components → 11 candidates → 3
> rejected by a live Gate 3 (3-year-max Sentinel-2 NDVI > 0.18) → 8
> survivors, all Monte-Carlo significant** (p = `0.000999000999000999`),
> with idealized burial depths of **1.27-1.45 m**. Gates 2 and 3 ran on
> real GLO-30 slope, Sentinel-2 NDVI and Open-Meteo precipitation; Gate 1
> (OSM) could not run because every Overpass mirror was unreachable, and
> that incompleteness is recorded rather than reported as a pass. **Honest outcome: 0 new catalog
> entries** — the fusion is single-date (no inter-date temporal
> persistence), and the 6-panel multimodal Gate-4 review **inspected all 8
> chips and rejected every one** as interdune-corridor / Δσ-gradient
> artifacts — no candidate survives, and no abstention is counted as a pass.
> Even the strongest one (+7.58 dB, fully inside the band) was a gradient edge,
> so round 11 must high-pass the Δσ field before mining (open rule `R10M18`).
> The
> 12-day-earlier same-pass L+S date (033, 2026-10-23) re-detects **none** of
> the 8 corridors (it yields 0 candidates), so every overlap is 0 — recorded
> as **cross-mode exploratory, not a temporal falsification**, because 033 is a
> `DHDH` product while 034 is `QPDH` and the in-band indicator fraction differs
> 4x (0.055 vs 0.150); same-mode dual-band persistence stays **unavailable**.
> Priority 2 was executed: the
> **Kutch S-band census matched 35/34 (all/Online) granules** with
> same-frame, same-date coverage for the verified L pair. **Wadi Howar:
> Bhoonidhi answers the search with its documented NO RESULTS FOUND
> response (HTTP 404) while control bboxes return granules in the same
> session** — so no S-band coverage there and its depth stays `null`. The
> Kutch inversion was **executed** (S-band DHNA granule 034_041_A_014,
> 2026-10-27) and returned an honest **negative**: the L-S differential at
> C049/C596 is only ~1.0 dB with 3.6-4.8 % of pixels inside the 3.5-9.5 dB
> penetration band. The formula would give 0.19 m, but that value is
> flagged `DIFFERENTIAL_OUTSIDE_PENETRATION_BAND`, so the catalog depth
> stays `null` and 0.19 m is not a burial estimate
> (`state/depth_inversion_round10_kutch.json`). **Agent 8's 4-tier memory
> store is initialised** at `state/memory/` under the `PASS_WADI_HOWAR`
> evolution gate (round 9, 2026-12-01), and **Agent 7 verified 1/4
> literature bounds** from bibliographic metadata (full-text extraction
> still pending; `docs/verified_claims.jsonl`). **Tests: 277 collected /
> 277 passed** (`outputs/pytest_report.txt`). The verified catalog still
> holds **6 features — round 10 added none**; the round-10 limitations are
> recorded, not hidden.

## Scientific core

| Quantity | Formulation |
|---|---|
| Skin depth (dry sand, eps''=0.012) | `delta_p = lambda_0 / (2 pi eps'')` — L: 3.18 m, S: 1.24 m |
| Subsurface differential | `delta_sigma_sub = 10 log10(L_HH) - 10 log10(S_HH)` (Refined-Lee filtered) |
| Volume depolarization (quad-pol) | `D_vol = L_HV / (L_HH + L_VV)` |
| Volume depolarization (DHDH dual-pol) | `D_vol_dp = 2·L_HV / (L_HH + 2·L_HV)` — cross-pol fraction of the dual-pol Span, bounded [0, 1] |
| Composite anomaly score | `S_anom = Z(delta_sigma) * I(S_HH < -16 dB) * (1 + Z(D_vol))`, MAD-robust z |
| Idealized burial depth | `d = delta_sigma * delta_p / 17.37` (two-way dry-sand attenuation) |

## Pipeline (multi-agent DAG)

```
Agent 0 orchestrator (SQLite event log, run manifest)
 └─ Agent 1 ingest: CMR search + frame-grouped AOI-coverage probes + EDL
     bearer-token presigned URL resolution + PARALLEL byte-range chunk reader
     (24-way GETs, gzip+shuffle filter-mask-aware decode; h5py-equivalence
     tested) of NISAR L2 GCOV (<=0.5 deg subtiles, RAM-bounded),
     10 m -> 20 m radiometric block-mean, ingest cache (ingest/science stages)
 └─ Agent 2 physics: Refined Lee speckle filter (5x5 edge-aligned spans),
     delta_sigma / D_vol / S_anom (quad) OR L-only surrogate S_live (DHDH;
     pol_mode + s_band provenance on every output)
 └─ Agent 3 topology: multi-scale Frangi (sigma 1-16 = 20-320 m channels),
     99.5th-pct threshold, skeletonize, networkx graphs, sinuosity/length/width
 └─ Agent 4 falsifier: G1 OSM infrastructure, G2 real Copernicus GLO-30 slope,
     G3 real Open-Meteo precip + NDVI (substitutions logged), G4 3-panel chip
     + VLM (deterministic surrogate when no API key; always logged)
 └─ Agent 5 truth auditor: Monte Carlo spatial permutation (N=1000, p<0.001),
     real multi-date temporal persistence, SHA-256 provenance, audit certificate
 └─ Agent 6 publisher: 300-DPI plates (synthetic + LIVE), CLI, CI, LaTeX preprint
```

## Install and run

```bash
pip install -e ".[dev,geo,earthdata]"
pytest -v                                   # the offline suite (200 collected / 200 passed; see outputs/pytest_report.txt)
subterra-sar scan --target thar_jaisalmer_core          # auto: live attempt + validation
subterra-sar scan --target thar_jaisalmer_core --mode live   # strict live (needs EDL token; course-informed subwindow)
subterra-sar scan --target thar_jaisalmer_core --mode live --stage ingest   # network phase only
subterra-sar scan --target thar_jaisalmer_core --mode live --stage science  # CPU phase from cache
subterra-sar scan --target kutch_northern_margin --mode live
subterra-sar scan --target ladakh_shyok_fan --mode live
```

### Enabling live ingestion

**Path A (recommended, verified working 2026-11-29) — EDL bearer token.**
An Earthdata Login JWT (`https://urs.earthdata.nasa.gov` → user menu →
generate EDL token) lets the pipeline bypass the URS OAuth redirect
entirely: the ASF/Cumulus egress proxy accepts `Authorization: Bearer` and
mints a presigned CloudFront URL directly (HTTP 303, ~1 h validity). Works
even from hosts where `urs.earthdata.nasa.gov` is TCP-unreachable (the
dev-sandbox case; see
[`state/anonymous_access_probe.md`](state/anonymous_access_probe.md)).

```bash
export SUBTERRA_EDL_TOKEN=<EDL-JWT>    # or EARTHDATA_TOKEN
subterra-sar scan --target thar_jaisalmer_core --mode live
```

**Path B — GitHub Actions**: add repository secret `EARTHDATA_TOKEN` (the
EDL JWT; `EARTHDATA_USERNAME`/`EARTHDATA_PASSWORD` also supported), then
run the **live-scan** workflow from the Actions tab. Artifacts: `outputs/`,
`catalog/`, `state/`.

**Path C — S-band control channel (Bhoonidhi, round 6).** NISAR S-band
GCOV lives only on ISRO's Bhoonidhi portal. Add repository secrets
`BHOO_USERNAME` / `BHOO_PASSWORD` (free registration,
https://bhoonidhi.nrsc.gov.in), then run the **bhoonidhi-sband** workflow:
an honest census of `NISAR_SSAR_GCOV` over the target AOI (and optionally
the download + AOI subtile extraction of specific granules, e.g. the
same-pass L+S frame picks). Client:
`src/subterra_sar/ingest/bhoonidhi.py` (12 offline tests; rate limits
auth 20/h, search 3/s, download 2/min enforced client-side; credentials
never logged).

## Repository map

| Path | Content |
|---|---|
| `configs/targets.yaml` | 3 AOIs (course-informed `subwindow_center` on Thar) + physics/mining/gate/verification thresholds |
| `src/subterra_sar/` | orchestrator, ingest (CMR/ASF stream + **Bhoonidhi S-band client**), physics, discovery, audit, viz, sim |
| `tests/` | physics invariants, falsification gates, byte-range streaming, Bhoonidhi client, subwindow placement (TDD) |
| `tools/bhoonidhi_sband_round.py` | Bhoonidhi census + best-granule download + subtile extraction (runs on Actions runners) |
| `tools/round10_*.py` | round-10 helpers: connectivity probe, 6-panel Gate-4 visual-review driver, and round finaliser (`round10_connectivity_probe.py`, `round10_visual_review.py`, `round10_finalize.py`) |
| `catalog/verified_anomalies.geojson` | LIVE verified catalog (zero fabricated features) |
| `catalog/AUDIT_CERTIFICATE.md` | full live telemetry + validation accounting (all 3 AOIs + round-10 record section) |
| `outputs/chips/round10_034/` | 11 six-panel Gate-4 review chips (S2 RGB, S2 SWIR clay B11/B12, GLO-30 relief, S-HH, L-HH, Δσ) with per-chip SHA-256 provenance |
| `outputs/validation/` | synthetic validation GeoJSONs (quarantined, SYNTHETIC- ids) |
| `outputs/figures/` | 300-DPI 4-panel plates + falsification funnels (incl. live rounds: 063-frame AOI-centre + course-window 164-frame Thar, Kutch, Ladakh) |
| `data/` | interim tensors, processed 7-band GeoTIFF stacks, candidates, gate traces |
| `state/run_manifest.json` | machine-readable audited mission record (all 3 targets + round6–round10 run registry) |
| `state/memory/` | Agent 8 4-tier memory store (`1_episodic_runs.sqlite`, `2_semantic_knowledge.json`, `3_failure_registry.yaml`, `4_evolution_generation.json`) under the `PASS_WADI_HOWAR` evolution gate |
| `state/bhoonidhi_sband_census.json` | NISAR S-band GCOV census over the Thar AOI (31/31 Online=Y in round 6; 24/24 Online in the round-10 Sep–Nov 2026 window) |
| `docs/verified_claims.jsonl` | Agent 7 literature-claim ledger — 1/4 bounds verified from metadata, the rest stay `[UNVERIFIED]` pending full-text extraction |
| `paper/main.tex` + `main.pdf` | auto-populated preprint (numbers from the manifest) |
| `docs/literature_review.md` | 31-source verified literature basis + gate-calibration table |
| `docs/paleochannel_course.md` | mapped Saraswati paleo-valley course vs the AOI + Gate-2.5 interdune-confounder design |
| `state/anonymous_access_probe.md` | per-source anonymous-access verdicts (curl stage traces) |

## Non-negotiable invariants (enforced in code)

1. **Zero hallucination / 100% provenance** — no live feature without a
   granule trace; synthetic artifacts carry `SYNTHETIC-` IDs and are
   quarantined from the live catalog.
2. **Memory-bounded streaming** — byte-range HDF5 slicing only; no full
   2–6 GB granule downloads.
3. **Adversarial falsification** — every candidate is presumed false until
   it survives Gates 1–4 + the Monte Carlo truth audit.
4. **Deterministic reproducibility** — sidecar manifests with UTC, SHA-256,
   EPSG, seeds, and a software-version hash on every artifact.

## License

MIT.
