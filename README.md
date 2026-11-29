# SubTerra-SAR

Dual-frequency (L-band 24 cm + S-band 9.4 cm) **NISAR subsurface paleochannel
discovery** with adversarial falsification, 100%-provenance auditing, and a
deterministic multi-agent orchestration pipeline.

> **Mission status (this round):** live NISAR ingestion is **blocked — no NASA
> Earthdata credentials** in the execution environment (exact anonymous CMR
> telemetry and byte-range probe errors are preserved verbatim in
> [`catalog/AUDIT_CERTIFICATE.md`](catalog/AUDIT_CERTIFICATE.md)). Real CMR
> queries confirmed 10–16 `NISAR_L2_GCOV_V1` granules per study AOI with
> direct URLs (Oct–Nov 2026 acquisitions). The complete discovery machinery
> is validated end-to-end on deterministic, clearly-labelled synthetic
> scenes: **35/35 tests pass**, all four falsification gates fire correctly,
> and the Monte Carlo truth verifier accepts only the injected truth channel
> (p = 9.99e-4, z = 64). The live verified catalog intentionally contains
> **zero** features — nothing is fabricated.

## Scientific core

| Quantity | Formulation |
|---|---|
| Skin depth (dry sand, eps''=0.012) | `delta_p = lambda_0 / (2 pi eps'')` — L: 3.18 m, S: 1.24 m |
| Subsurface differential | `delta_sigma_sub = 10 log10(L_HH) - 10 log10(S_HH)` (Refined-Lee filtered) |
| Volume depolarization | `D_vol = L_HV / (L_HH + L_VV)` |
| Composite anomaly score | `S_anom = Z(delta_sigma) * I(S_HH < -16 dB) * (1 + Z(D_vol))`, MAD-robust z |
| Idealized burial depth | `d = delta_sigma * delta_p / 17.37` (two-way dry-sand attenuation) |

## Pipeline (multi-agent DAG)

```
Agent 0 orchestrator (SQLite event log, run manifest)
 └─ Agent 1 ingest: CMR search (earthaccess/requests) + fsspec/h5py byte-range
     streaming of NISAR L2_GCOV (<=0.5 deg subtiles, RAM-bounded)
 └─ Agent 2 physics: Refined Lee speckle filter (5x5 edge-aligned spans),
     L/S co-registration, delta_sigma / D_vol / S_anom, 7-band GeoTIFF
 └─ Agent 3 topology: multi-scale Frangi (sigma 1/2/4/8), 99.5th-pct
     threshold, skeletonize, networkx graphs, sinuosity/length/width metrics
 └─ Agent 4 falsifier: G1 OSM infrastructure, G2 DEM slope/dune azimuth,
     G3 NDVI/precip, G4 3-panel chip + VLM (deterministic surrogate when no
     API key; substitution always logged)
 └─ Agent 5 truth auditor: Monte Carlo spatial permutation (N=1000, p<0.001),
     two-cycle temporal persistence, SHA-256 provenance, audit certificate
 └─ Agent 6 publisher: 300-DPI plates, CLI, CI, LaTeX preprint
```

## Install and run

```bash
pip install -e ".[dev,geo,earthdata]"
pytest -v                                   # 35 offline tests on synthetic tensors
subterra-sar scan --target thar_jaisalmer_core          # auto: live attempt + validation
subterra-sar scan --target thar_jaisalmer_core --mode live   # strict live (needs creds)
subterra-sar scan --target kutch_northern_margin --mode synthetic
```

### Enabling live ingestion

Provide NASA Earthdata Login credentials either way, then re-run `--mode live`:

```bash
export EARTHDATA_USERNAME=...   EARTHDATA_PASSWORD=...
# or ~/.netrc:
# machine urs.earthdata.nasa.gov login <user> password <pass>
```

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
