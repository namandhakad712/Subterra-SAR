# SubTerra-SAR

Dual-frequency (L-band 24 cm + S-band 9.4 cm) **NISAR subsurface paleochannel
discovery** with adversarial falsification, 100%-provenance auditing, and a
deterministic multi-agent orchestration pipeline.

> **Mission status (updated 2026-12-19, ROUND 17 — LIVE DUAL-BAND L−S & FULL QUAD-POL QPDH PURE-PHYSICS AUDIT OF WESTERN THAR [0/18 SURVIVORS, HONEST ZERO] + CLEAN MANUSCRIPT REWRITE):**
> Live authenticated NASA Earthdata (`NISAR_L2_GCOV_V1`, including full `3x3` `QPDH`) and ISRO Bhoonidhi (`NISAR_SSAR_GCOV`) dual-band campaigns verified **26 NASA L-band (6 QPDH) + 219 online Bhoonidhi S-band** granules over the Western Thar Sand Sea, while proving **0 online Bhoonidhi S-band granules** (`HTTP 404`) over Rub' al Khali (183 L-band) and Sahara Wadi Howar (66 L-band). Streaming 8 live granules across **1,938 km²** independently confirmed **0/9** Round-14 reaches (`R01`–`R09`) enter the `[3.5, 9.5] dB` dry-sand penetration band (`|L - S| = 1.01–2.22 dB`, with `QPDH` dihedral double-bounce `alpha = 74.8°–81.4°` on `R06/R07/R09`). A pure-physics, **zero-ML**, **zero-DEM-input (`R15M3`)** dual-band `L − S` and `QPDH` scan across **1,728 km²** of the hyper-arid Western Thar Sand Sea (`WT1`–`WT3`, **349.20 km²** strictly unmasked `NDVI_max_3yr <= 0.14` & outside 150 m live OSM) produced **0** narrow-scale candidates, **0/18** broad-scale gate survivors, **0/8** Gate 4 six-panel visual survivors (`state/round17_gate4_visual_review.jsonl`), and scale-independent `|L - S| >= 3.5 dB` connected-component spans capped at **0.24–0.45 km** (vs. `2.0 km` gate)—physically explained by active 10–30 m mega-draa sand cover exceeding L-band imaging depth (~0.8–1.6 m). Round-9 `catalog/verified_anomalies.geojson` stays **untouched at 6 features** with `depth_estimate_m: null`, the LaTeX preprint (`paper/main.pdf`) has been cleanly rewritten top-to-bottom, and the offline suite reports **300 passed (4 local-OSM skipped)**. See [`HANDOFF_ROUND17.md`](HANDOFF_ROUND17.md), [`outputs/figures/round17_fig1_western_thar_dualband_ls_qpdh_plate.png`](outputs/figures/round17_fig1_western_thar_dualband_ls_qpdh_plate.png), and [`paper/main.pdf`](paper/main.pdf).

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
pytest -v                                   # the offline suite (300 passed / 4 local-OSM skipped; see outputs/pytest_report.txt)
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


## Round 16: Full Multi-Sensor Physical Falsification of R01–R18 & Modality Firewall (`R15M3`)

Following an independent scientific audit of Commit `530cf83`, all evolutionary ML runs were halted (`7260013705553772545` retired at 857 candidates under **`R15M3`**, banning DEM input channels whenever Gate 2 evaluates on DEM) and all 18 Round-14 Thar S-band reaches were audited end-to-end across Gates 1–4 (`catalog/round16_r01_r18_full_audit.csv`, `outputs/chips/round16_r01_r18/`):

| Falsification Stage | Surviving Reaches | Key Empirical Finding |
| :--- | :---: | :--- |
| Round 14 S-Band Unseen-T2 (Candidate 463) | **18 / 18** | 23.42 km local / 23.55 km cloud across 5 Thar corridors |
| + Gate 1: Live Overpass OSM (`100 m` buffer, `< 15%`) | **12 / 18** | Rejects `R01, R02, R05, R07, R09` (`power=line`, 0–6 m) & `R08` (`railway=rail`, 36.7 m) |
| + Gate 2: Copernicus GLO-30 Strict (`slope <= 3.5°`, `TPI <= +2.0 m`) | **10 / 18** | Rejects `R14` (`+3.08 m` sand mound) & `R06` (`+2.34 m` hilltop) |
| + Gate 2.5: 1 km Flanking GST & Interdune Periodicity | **4 / 18** | Flags all 4/4 Pugal troughs (`R10`–`R13`, `-4.29 to -5.14 m`) + `R15, R17` (`delta=9.16°`) |
| + Gate 3: Sentinel-2 L2A 3-Yr Max NDVI (2024–2026, `< 0.18`) | **0 / 18** | Every reach greens seasonally (`NDVI_max_3yr = 0.186–0.768`; 0/18 pass `<= 0.14` or `< 0.18`) |
| + Gate 4: 18/18 Six-Panel Visual Audit (10 m Dry RGB) | **0 / 18** | Zero optically invisible channels; 18/18 surface farms, playas, villages, expressway, or visible wash |

![Round 16 Physical Falsification Summary Plate](outputs/figures/round16_fig1_r01_r18_physical_falsification_plate.png)

- **NASA CMR L-Band Readiness:** 50 live `NISAR_L2_GCOV_V1` granules indexed across the 5 Thar corridors (`7` Jaisalmer-NE, `7` Chandan–Lathi, `13` Pugal–Ranjitpura, `15` Khajuwala–Anupgarh, `8` Rawatsar–Pallu); streaming blocked by `HTTP 401` (`SUBTERRA_EDL_TOKEN` length 21, non-JWT).
- **Catalog Integrity:** Round-9 `catalog/verified_anomalies.geojson` frozen at **6 features** (`depth_estimate_m: null`).

