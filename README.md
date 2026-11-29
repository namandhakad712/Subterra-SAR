# SubTerra-SAR

Dual-frequency (L-band 24 cm + S-band 9.4 cm) **NISAR subsurface paleochannel
discovery** with adversarial falsification, 100%-provenance auditing, and a
deterministic multi-agent orchestration pipeline.

> **Mission status (updated 2026-11-29):** the discovery machinery is
> validated end-to-end on deterministic, clearly-labelled synthetic scenes:
> **41/41 tests pass**, all four falsification gates fire correctly, the
> Monte Carlo truth verifier accepts only the injected truth channel
> (p = 9.99e-4, z = 64), and the physics now also supports **DHDH dual-pol
> granules** (the mode actually flown over Thar). Live NISAR ingestion is
> **blocked only on NASA Earthdata credentials** — and because the dev
> sandbox cannot reach the Earthdata login portal (TCP blackholed; curl
> stage traces in
> [`state/anonymous_access_probe.md`](state/anonymous_access_probe.md)),
> live scans run via the **live-scan** GitHub Actions workflow: add the
> two repo secrets, click Run — see
> [issue #1](https://github.com/namandhakad712/Subterra-SAR/issues/1).
> The verified literature basis (31 sources, anti-fabrication checked) is in
> [`docs/literature_review.md`](docs/literature_review.md). The live
> verified catalog intentionally contains **zero** features — nothing is
> fabricated.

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
 └─ Agent 1 ingest: CMR search (earthaccess/requests) + fsspec/h5py byte-range
     streaming of NISAR L2_GCOV (<=0.5 deg subtiles, RAM-bounded)
 └─ Agent 2 physics: Refined Lee speckle filter (5x5 edge-aligned spans),
     L/S co-registration, delta_sigma / D_vol / S_anom, 7-band GeoTIFF
     (quad-pol AND DHDH dual-pol; pol_mode recorded on every output)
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
pytest -v                                   # 41 offline tests on synthetic tensors
subterra-sar scan --target thar_jaisalmer_core          # auto: live attempt + validation
subterra-sar scan --target thar_jaisalmer_core --mode live   # strict live (needs creds)
subterra-sar scan --target kutch_northern_margin --mode synthetic
```

### Enabling live ingestion

**Path A (recommended) — GitHub Actions**, works even where the dev sandbox
cannot reach the Earthdata portal: add repository secrets
`EARTHDATA_USERNAME` / `EARTHDATA_PASSWORD` (Settings → Secrets and
variables → Actions → New repository secret), then run the **live-scan**
workflow from the Actions tab (target `thar_jaisalmer_core`, mode `live`).
Artifacts: `outputs/`, `catalog/`, `state/`. Full how-to:
[issue #1](https://github.com/namandhakad712/Subterra-SAR/issues/1).

**Path B — local**, only where egress to `urs.earthdata.nasa.gov` exists:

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
