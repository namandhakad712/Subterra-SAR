# SubTerra-SAR

Dual-frequency (L-band 24 cm + S-band 9.4 cm) **NISAR subsurface paleochannel
discovery** with adversarial falsification, 100%-provenance auditing, and a
deterministic multi-agent orchestration pipeline.

> **Mission status (updated 2026-11-29, LIVE ROUND COMPLETE):** the
> discovery machinery is validated end-to-end on synthetic scenes AND has
> now **EXECUTED ON REAL NISAR L2 GCOV GRANULES**: parallel byte-range
> streaming (24-way chunk GETs, gzip+shuffle decode) of
> `NISAR_L2_PR_GCOV_034_063_D_075_4005_DHDH_A_20261028T135702` + a real
> second-date granule for temporal persistence, real Copernicus GLO-30 DEM
> slope + real Open-Meteo precipitation, through Gates 1-4 + Monte Carlo.
> **Honest outcome: zero verified live anomalies** — 256 ridge fragments,
> every one falsified (< 2 km; largest 1.71 km; sensitivity analysis in
> `state/live_pass1_note.md`). No S-band grids exist in ANY matched granule
> (census: 11/11 Thar granules LSAR-only), so the live chain ran the
> documented L-only dual-pol surrogate and **withheld burial-depth
> inversion**. A VLM adversarial review of the real-data plate is recorded
> in `state/gate4_vlm_live_review.md`. **55/55 tests pass.** The live
> verified catalog intentionally contains zero fabricated features.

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
pytest -v                                   # 55 offline tests (synthetic + live pipeline + parallel reader)
subterra-sar scan --target thar_jaisalmer_core          # auto: live attempt + validation
subterra-sar scan --target thar_jaisalmer_core --mode live   # strict live (needs EDL token)
subterra-sar scan --target thar_jaisalmer_core --mode live --stage ingest   # network phase only
subterra-sar scan --target thar_jaisalmer_core --mode live --stage science  # CPU phase from cache
subterra-sar scan --target kutch_northern_margin --mode synthetic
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

## Repository map

| Path | Content |
|---|---|
| `configs/targets.yaml` | 3 AOIs + physics/mining/gate/verification thresholds |
| `src/subterra_sar/` | orchestrator, ingest, physics, discovery, audit, viz, sim |
| `tests/` | physics invariants, falsification gates, byte-range streaming (TDD) |
| `catalog/verified_anomalies.geojson` | LIVE verified catalog (empty until creds) |
| `catalog/AUDIT_CERTIFICATE.md` | full live telemetry + validation accounting |
| `outputs/validation/` | synthetic validation GeoJSONs (quarantined, SYNTHETIC- ids) |
| `outputs/figures/` | 300-DPI 4-panel plates + falsification funnels |
| `data/` | interim tensors, processed 7-band GeoTIFF stacks, candidates, gate traces |
| `state/run_manifest.json` | machine-readable audited mission record |
| `paper/main.tex` + `main.pdf` | auto-populated preprint (numbers from the manifest) |
| `docs/literature_review.md` | 31-source verified literature basis + gate-calibration table |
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
