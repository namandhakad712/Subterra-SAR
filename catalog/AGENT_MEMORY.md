# SUBTERRA-SAR AGENT MEMORY — CROSS-ROUND HANDOFF
> **Purpose:** durable mission memory so the next agent session can resume
> without loss. This file + the repository ARE the memory (conversation
> context does not persist). Last updated: 2026-11-29 UTC (research round:
> literature basis + network diagnosis + dual-pol DHDH + live-scan workflow).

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

## 1b. RESEARCH ROUND 2026-11-29 (post-publication; Agent-0 + 2 subagents)

| Item | Result |
|---|---|
| Subagent 3-a literature review | `docs/literature_review.md` — 31 verified refs (CrossRef/OpenAlex live-checked), 13-row gate-calibration table. Key: L-band imaging depth ≤1.5 m hyperarid / 2–3 m dune sand; channels dark-by-default but caliche-bright (RR-1/2/3); NISAR validated GCOV released 2026-11-06 (acquisitions ≥2026-10-21); Thar granules are DHDH dual-pol; −18 dB S-band prior is [UNVERIFIED] → re-estimate from in-scene gamma-0 stats |
| Subagent 3-b network probe | `state/anonymous_access_probe.{json,md}` — CMR/ASF/CDSE search WORKS-ANON (Thar 10 / Kutch 16 / Ladakh 12 reconfirmed; CDSE 5 S1 GRD over Thar); every science-byte path NEEDS-AUTH; ROOT CAUSE of old FSTimeoutError = `urs.earthdata.nasa.gov:443` TCP-blackholed from sandbox (data host itself healthy: DNS/TCP/TLS-1.3 fine, GET→302→URS auth). `api.asf.alaska.edu` DNS fails — alias `api.daac.asf.alaska.edu` works |
| Dual-pol (DHDH) physics | DONE, TDD: `subsurface_decomposition(..., l_vv=None)` → `pol_mode="dual"`, `D_vol_dp=2HV/(HH+2HV)` ∈ [0,1]; reader already tolerated missing VVVV; 4 new tests |
| EDL bearer-token streaming | DONE, TDD: `open_https(fs=...)` / `stream_granule_slice(fs=...)`; orchestrator uses `earthaccess.get_fsspec_https_session()` when login OK (basic auth alone cannot clear URS OAuth); 2 new tests |
| live-scan workflow | `.github/workflows/live_scan.yml` — workflow_dispatch, secrets-guarded, runs scans on GitHub runners (clean URS egress), uploads outputs/catalog/state artifacts |
| GitHub issues | #1 creds blocker (step-by-step how-to), #2 S-band control channel (Bhoonidhi vs Sentinel-1 CDSE; agent rec: CDSE), #3 full live chain checklist, #4 Gate-4 VLM key |
| Tests | 41/41 green (35 + 6 new), both plain `pytest` and `python -m pytest` |

## 1c. LIVE ROUND 2026-11-29 (Agent-0; REAL NISAR data, zero fabrication)

| Item | Result |
|---|---|
| EDL bearer-token route | **VERIFIED WORKING**: user-provided EDL JWT (`/home/z/my-project/.edl_token`, chmod 600, NEVER committed) — ASF/Cumulus egress accepts `Authorization: Bearer` → HTTP 303 → presigned CloudFront (1 h). **Bypasses the URS OAuth redirect entirely — the old "sandbox cannot reach URS" blocker is SOLVED** | 
| Parallel chunk reader | `ingest/parallel_chunk_reader.py`: 24-way parallel range GETs + filter-mask-aware gzip+shuffle decode; h5py-equivalence unit-tested (NaN regions, partial edge chunks, unallocated fill). Single connection 0.5 MiB/s → 4-8 MiB/s parallel (measured) |
| Granule selection | CMR footprints are nominal frames; probe 4x4 km AOI-centre window per frame. Thar: only frame `063_D_075` covers the AOI centre (164_D_075 / 041_A_015 all-NaN there). Primary = 034_063 (10-28), secondary = 036_063 (11-21) — real 24-day pair |
| LIVE scan EXECUTED | 2500x2500 @ 20 m, valid 1.0, EPSG:32642; real GLO-30 slope (mean 1.24 deg) + real Open-Meteo precip (0.0 mm) + OSM/NDVI substitutions logged; stage split `--stage ingest|science` with ingest cache (`data/interim/{tid}_live_ingest.npz+.meta.json`) |
| S-band census | **11/11 matched Thar granules carry NO SSAR grids** (incl. provisional 2026-06-17) → L-only dual-pol surrogate `S_live = Z(-L_HH_dB)*(1+Z(D_vol_dp))`, provenance on every output; **burial-depth inversion WITHHELD** (delta_sigma_sub unobservable) |
| Honest outcome | **0 verified live anomalies** — 256 ridge fragments all falsified (<2 km; largest 1.71 km; sensitivity 99.5→98.0 pct x sigma 1-16 px: max 1.7 km). `state/live_pass1_note.md`; Frangi scales extended to [1,2,4,8,16] per literature (20-320 m) |
| VLM Gate-4 review | REAL vision-model adversarial review of the live plate recorded verbatim: `state/gate4_vlm_live_review.md` (no seams, co-registered, real SAR stats; dark NE-SW corridors = interdune-confounded) |
| Tests | **55/55 green** (41 + 8 live-pipeline + 5 parallel-reader + 1 stage); TDD red evidence `state/tdd_red_live.txt` |
| Research | `docs/research_notes_round3.md` — **S-band GCOV IS released, Bhoonidhi-only (Cycle 25+, 2026-07-08)**; Govil & Mishra 2022 is the direct Jaisalmer predecessor study; NRSC Saraswati report = course maps for subwindow placement |
| Issues | #1 closed earlier; **#3 (full live chain) CLOSED COMPLETED**; #2 updated (rec: Bhoonidhi S-band, not Sentinel-1); #4 updated (VLM review executed at Agent-0 level) |

## 2. EXACT BLOCKERS (updated 2026-11-29, post-live-round)

1. ~~NASA Earthdata credentials~~ **SOLVED**: EDL bearer JWT works from the
   sandbox (`SUBTERRA_EDL_TOKEN`/`EARTHDATA_TOKEN` env; token value at
   `/home/z/my-project/.edl_token`, NEVER commit). URS-blackhole no longer
   matters. NOTE: user pasted the JWT in chat — recommend rotating it
   after the project ends.
2. **S-band for the full L/S decomposition**: ASF/NASA hosts L-band GCOV
   only; **NISAR S-band GCOV lives at ISRO Bhoonidhi (Cycle 25+, from
   2026-07-08) — VERIFIED** (research notes round 3). Need: free
   Bhoonidhi registration/credentials. Then ingest `NISAR_S2_*_GCOV` over
   the AOI and run the blueprint `delta_sigma_sub` + burial-depth
   inversion (code path already implemented + unit-tested).
3. Subwindow placement: pass-1/2 scanned the AOI bbox CENTRE only. Next:
   extract the mapped Ghaggar-Hakra course from the NRSC Saraswati report
   and place 50x50 km subwindows ON the course (see research notes §4).
4. OSM Overpass: all 3 mirrors unreachable from sandbox (substitution
   logged; issue #3 checklist). NDVI: S2 needs CDSE OAuth (substitution
   logged). In-pipeline Gate 4 still deterministic surrogate (no VLM key
   in pipeline env; issue #4).

## 3. WHAT THE NEXT AGENT MUST DO (in order)

1. **Ask the user for Bhoonidhi (ISRO) credentials** (free registration at
   https://bhoonidhi.nrsc.gov.in) — the ONLY remaining data blocker for
   the full L/S `delta_sigma_sub` decomposition + burial-depth inversion.
   Then: ingest `NISAR_S2_*_GCOV` over the Thar AOI (same bearer/parallel
   reader pattern if Bhoonidhi supports it; check their auth model),
   co-register with the L-band GCOV, run `subsurface_decomposition(..., s_hh)`
   (blueprint path — already implemented + tested).
2. Subwindow iteration along the mapped course: open the NRSC Saraswati
   report (`docs/research_notes_round3.md` §2 URL), extract course coords,
   scan additional 50x50 km subwindows ON the course (run_live_scan's
   `subtile_half_m`/AOI-centre probe logic generalizes).
3. Keep the push protocol (unchanged): token at `/home/z/my-project/.ghtoken`
   (never committed; one-shot git credential helper; value-scan
   `git grep -l -F "$(cat /home/z/my-project/.ghtoken)" $(git rev-list --all)`
   must output nothing before every push). `ci` workflow must stay green
   after each push (matrix 3.11+3.12).
4. Tests must stay 55/55 under BOTH plain `pytest` and `python -m pytest`,
   then re-run the audit (`subterra-sar audit`). Rotate the user's pasted
   EDL JWT + GitHub PAT at project end (both appeared in chat).

## 4. KEY PATHS

- Repo root: `/home/z/my-project/subterra-sar/`
- Run manifest (machine-readable mission record): `state/run_manifest.json`
- Audit certificate: `catalog/AUDIT_CERTIFICATE.md`
- Live byte-range probe telemetry: `state/live_byte_range_probe.json`
- Anonymous access probe (2026-11-29): `state/anonymous_access_probe.{json,md}`
- Literature basis: `docs/literature_review.md`
- Deliverables copy: `/home/z/my-project/download/subterra-sar-deliverables/`
- Repo zip: `/home/z/my-project/download/subterra-sar-repo.zip`
- GitHub repo: https://github.com/namandhakad712/Subterra-SAR (see §6)

## 5. TECHNICAL NOTES / GOTCHAS (learned this round)

- `refined_lee` uses the guide (pol span) ONLY for edge-direction selection;
  local mean/variance must come from the filtered channel itself (guide-
  magnitude substitution inflates cross-pol ~18x and breaks D_vol).
- S-band background must match L-band (−18 dB) over featureless sand so
  Δσ_sub ≈ 0; the S < −16 dB indicator then gates ~2–3% of pixels.
  (Lit review: the −18 dB prior is [UNVERIFIED] — re-estimate from real
  in-scene gamma-0 statistics before live Gate-1 calibration.)
- Frangi 99.5th-percentile threshold is rank-based: injected feature
  footprints must stay well under 0.5% of scene pixels or they self-compete
  and fragment (channel radius 1.0–1.25 px at 20 m works).
- Monte Carlo p uses (1+count)/(N+1); p<0.001 REQUIRES N=1000 (min p=1/1001).
- HV contrast must EXCEED HH/VV contrast for rough beds (D_vol rises), else
  the (1+Z(D_vol)) factor suppresses S_anom on the target.
- `cmr_granule_query` never raises; injectable `request_fn` for tests.
- numpy scalars must be cast to python before `json.dump` (see `_jsonify`).
- Sandbox recycle can DELETE subterra-sar/.git: a platform checkpoint repo
  (root /home/z/my-project, UUID messages, no remotes) then absorbs the
  tree and chmods tests/__init__.py +x. Rebuild: `git init -b main; git
  remote add origin <url>; <cred-helper> fetch origin main; git reset
  origin/main` (keeps working tree); `chmod 644 tests/__init__.py`; commit
  new files; token value-scan before pushing.
- NISAR Thar granules are DHDH (HH/HV, no VVVV): use the dual-pol path
  (l_vv=None → pol_mode="dual"). Quad-pol fixtures/tests remain for
  full-pol granules.
- EDL streaming needs the earthaccess fsspec https SESSION (bearer token),
  not basic auth: `open_https(fs=earthaccess.get_fsspec_https_session())`.
- `api.asf.alaska.edu` DNS fails from sandbox; alias
  `api.daac.asf.alaska.edu` works. NISAR .h5 ≈ 6.2 GiB — byte-range
  subtiles only, never full files.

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
- Research round (2026-11-29, later): 2 subagents (literature review →
  `docs/literature_review.md`; network probe →
  `state/anonymous_access_probe.*`); DHDH dual-pol + EDL fs-session
  streaming implemented TDD (41/41); `live_scan.yml` workflow; issues #1–#4
  filed; README + this memory updated. Details in §1b.

## 7. MISSION INVARIANTS (still binding)

Zero fabrication / 100% provenance; memory-bounded byte-range streaming
(≤0.5° subtiles); adversarial falsification before any catalog entry;
sidecar manifests with UTC+SHA-256+seed+EPSG+software hash on every artifact.
