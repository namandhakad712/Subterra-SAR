# SUBTERRA-SAR AGENT MEMORY — CROSS-ROUND HANDOFF
> **Purpose:** durable mission memory so the next agent session can resume
> without loss. This file + the repository ARE the memory (conversation
> context does not persist). Last updated: 2026-11-29 UTC (post GitHub
publication).

**Sandbox-recycle note:** the sandbox was recycled mid-round (10:27 UTC) and
pruned `data/` (regenerable artifacts). The deterministic mission round was
re-run with seed 42 and reproduced IDENTICAL results (4 candidates/target,
gates G1/G2/G3 = 1 each, 1 verified/target, p=9.99e-4, L=15.942 km) —
reproducibility invariant empirically confirmed. Latest run_id:
`subterra-c64ab9ba` (see state/run_manifest.json).

## 1. WHAT THIS ROUND COMPLETED (Phases 1–5 of the master blueprint)

| Phase | Status | Evidence |
|---|---|---|
| 1. Repo structure + dependencies | DONE | `/home/z/my-project/subterra-sar/` (full tree per blueprint §4.1); python 3.12, all deps present system-wide incl. rasterio/geopandas/earthaccess 1.0.0 |
| 2. Tests FIRST (TDD) | DONE | Red state captured in `state/tdd_red_evidence.txt` (3 collection errors before implementation) → **35/35 green** (`outputs/pytest_report.txt`) |
| 3. NASA Earthdata connect + byte-range + decomposition + gates + MC | ATTEMPTED, BLOCKED at credentials | Anonymous CMR search SUCCEEDED (real telemetry): Thar 10× `NISAR_L2_GCOV_V1` hits, Kutch 16, Ladakh 12 (+ provisional all-time counts); real granule URLs captured. Byte-range streaming code path exists (`ingest/asf_stream.py::stream_granule_slice`) but anonymous probe failed (`FSTimeoutError`, recorded verbatim). NO credentials in env/netrc → outcome `BLOCKED_NO_CREDENTIALS`. **Zero data fabricated.** |
| 4. No-fabrication + iterate secondary targets | DONE | All 3 targets iterated (thar primary; kutch, ladakh secondary). Full telemetry per target in `catalog/AUDIT_CERTIFICATE.md` + `state/run_manifest.json` |
| 5. Outputs | DONE | Live catalog (empty, honest), 3× synthetic validation GeoJSONs, 3× 300-DPI plates + funnels, pytest report, LaTeX preprint `paper/main.pdf` (auto-populated from manifest) |

**Synthetic validation results (NON-FLIGHT, machinery proof):** per target
(419.4 km² each, seed 42): 4 candidates → G1×1 (pipeline SI=1.00, OSM
overlap), G2×1 (dune-flank lag, mean slope 20°), G3×1 (veg canal, NDVI 0.32),
G4×0 → 1 verified truth-channel analogue: MC p=9.99e-4 (z=64), temporal
overlap 100%, SI 1.66, width 61 m, depth estimate 1.8 m (injected truth 1.8 m).

## 2. EXACT BLOCKERS (why live data did not flow)

1. **NASA Earthdata credentials ABSENT** (no `~/.netrc`, no
   `EARTHDATA_USERNAME/PASSWORD`). CMR search is anonymous and works; granule
   DOWNLOAD/byte-range needs EDL auth. Sandbox HTTPS to
   `nisar.asf.earthdatacloud.nasa.gov` also timed out anonymously
   (`FSTimeoutError` — may additionally require creds to even redirect).
2. Overpass API (OSM) unreachable from sandbox (`Network is unreachable`).
   Gate 1 used bundled proxy vectors in synthetic mode.
3. No VLM API key → Gate 4 ran deterministic surrogate (logged on every record).
4. ISRO Bhoonidhi S-band not configured; Sentinel-1 fallback implemented but
   not exercised live.

## 3. WHAT THE NEXT AGENT MUST DO (in order)

1. **Ask the user for** (a) NASA Earthdata credentials (`.netrc` or env
   vars) — the ONLY hard blocker left for live mode; (b) optionally a VLM
   API key for Gate 4; (c) optionally Bhoonidhi S-band credentials.
   (GitHub repo + token: RECEIVED AND WIRED this round, see §6.)
2. With Earthdata creds:
   `cd /home/z/my-project/subterra-sar && PYTHONPATH=src python3 -m subterra_sar.cli scan --target thar_jaisalmer_core --mode live`
   The full streaming path is implemented (`NisarGcovReader.open_https` +
   `stream_granule_slice` + earthaccess login). Target URLs already known,
   e.g. Thar: `NISAR_L2_PR_GCOV_033_164_D_075_4005_DHDH_A_20261023T140521...h5`
   (see `state/live_byte_range_probe.json` and `state/run_manifest.json`).
3. GitHub (DONE 2026-11-29): repo is LIVE at
   https://github.com/namandhakad712/Subterra-SAR (branch `main`). To push:
   token file `/home/z/my-project/.ghtoken` (OUTSIDE the repo, never
   committed) used via a one-shot git credential helper. Before EVERY push,
   scan the token VALUE: `git grep -l -F "$(cat /home/z/my-project/.ghtoken)"
   $(git rev-list HEAD)` — it must output nothing. CI: the `ci` workflow runs the offline synthetic suite on
   every push/PR (matrix 3.11+3.12) — check it green after each push.
4. Re-run `pytest` (must stay 35/35 under BOTH plain `pytest` and
   `python -m pytest` — guaranteed by `tests/__init__.py` +
   `pythonpath=["src","."]`), then re-run the audit (`subterra-sar audit`).

## 4. KEY PATHS

- Repo root: `/home/z/my-project/subterra-sar/`
- Run manifest (machine-readable mission record): `state/run_manifest.json`
- Audit certificate: `catalog/AUDIT_CERTIFICATE.md`
- Live byte-range probe telemetry: `state/live_byte_range_probe.json`
- Deliverables copy: `/home/z/my-project/download/subterra-sar-deliverables/`
- Repo zip: `/home/z/my-project/download/subterra-sar-repo.zip`
- GitHub repo created this round (see §6)

## 5. TECHNICAL NOTES / GOTCHAS (learned this round)

- `refined_lee` uses the guide (pol span) ONLY for edge-direction selection;
  local mean/variance must come from the filtered channel itself (guide-
  magnitude substitution inflates cross-pol ~18x and breaks D_vol).
- S-band background must match L-band (−18 dB) over featureless sand so
  Δσ_sub ≈ 0; the S < −16 dB indicator then gates ~2–3% of pixels.
- Frangi 99.5th-percentile threshold is rank-based: injected feature
  footprints must stay well under 0.5% of scene pixels or they self-compete
  and fragment (channel radius 1.0–1.25 px at 20 m works).
- Monte Carlo p uses (1+count)/(N+1); p<0.001 REQUIRES N=1000 (min p=1/1001).
- HV contrast must EXCEED HH/VV contrast for rough beds (D_vol rises), else
  the (1+Z(D_vol)) factor suppresses S_anom on the target.
- `cmr_granule_query` never raises; injectable `request_fn` for tests.
- numpy scalars must be cast to python before `json.dump` (see `_jsonify`).

## 6. GITHUB STATE

- **Repo LIVE since 2026-11-29:** https://github.com/namandhakad712/Subterra-SAR
  (user-created; fine-grained PAT: 39 permissions, 1 repo, expires
  2027-01-28; token stored at `/home/z/my-project/.ghtoken`, chmod 600,
  OUTSIDE the repo and never committed — the token VALUE was verified
  absent from every commit via fixed-string grep across all git history).
- Initial commit `e634c96` pushed to `main`: full tree, 57 files (~30 MB
  tracked) incl. 300-DPI plates + `paper/main.pdf`. `data/` NOT pushed
  (regenerable deterministically with seed 42; excluded via `.gitignore`).
- CI (`.github/workflows/ci.yml`): first run FAILED — `from tests.conftest
  import ...` breaks under plain `pytest` (repo root not on sys.path, unlike
  `python -m pytest`). Fixed: added `tests/__init__.py`, set
  `pythonpath=["src","."]` in pyproject, CI uses `python -m pytest`, matrix
  widened to 3.11 + 3.12. Local re-verified 35/35 under BOTH styles.
- MCP plugin identity is `rankify-ai` (read access to the repo); real pushes
  go via the user's token + git CLI (handles binaries; MCP `push_files` is
  text-only).
- Recommend the user ROTATE the PAT after mission end (it was pasted in
  chat).

## 7. MISSION INVARIANTS (still binding)

Zero fabrication / 100% provenance; memory-bounded byte-range streaming
(≤0.5° subtiles); adversarial falsification before any catalog entry;
sidecar manifests with UTC+SHA-256+seed+EPSG+software hash on every artifact.
