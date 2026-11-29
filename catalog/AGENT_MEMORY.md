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

## 2. EXACT BLOCKERS (updated 2026-11-29 with full network diagnosis)

1. **NASA Earthdata credentials ABSENT** (still the only hard blocker for
   bytes) AND **sandbox egress to `urs.earthdata.nasa.gov:443` is
   TCP-blackholed** (DNS/TCP/TLS to the data host are fine; the OAuth
   redirect target is what times out — curl stage traces in
   `state/anonymous_access_probe.md`). Consequence: live ingestion MUST run
   on GitHub Actions runners (live-scan workflow) or any host with URS
   egress; credentials alone do NOT fix the sandbox.
2. **S-band control channel**: CMR hosts L-band GCOV ONLY; NISAR S-band is
   Bhoonidhi-only (lit review row 11). Recommendation: Sentinel-1 C-band
   via CDSE as the control (anonymous search verified; download needs free
   CDSE creds) — decision pending, issue #2.
3. Overpass API (OSM) unreachable from sandbox; Gate 1 used bundled proxy
   vectors in synthetic mode. Runner reachability unverified (issue #3).
4. No VLM API key → Gate 4 deterministic surrogate (always logged; issue #4).

## 3. WHAT THE NEXT AGENT MUST DO (in order)

1. **The ONE thing needed from the user:** NASA Earthdata credentials
   (free, https://urs.earthdata.nasa.gov/). When they arrive either (a) the
   user adds repo secrets EARTHDATA_USERNAME/EARTHDATA_PASSWORD and runs
   the live-scan workflow from the Actions tab, or (b) the agent sets the
   secrets itself (PUT /repos/namandhakad712/Subterra-SAR/actions/secrets/
   {name} — value libsodium-sealed with the repo public key via pynacl;
   token has Secrets R/W) and triggers via POST .../actions/workflows/
   live_scan.yml/dispatches with {"ref":"main","inputs":{"target":
   "thar_jaisalmer_core","mode":"live"}}. NEVER attempt live mode from the
   sandbox (URS egress blocked, §2).
2. After the first live run: fetch artifacts (outputs/, catalog/, state/),
   inspect run_manifest.json byte_range_attempts, then implement issue #3
   (full live chain). Issue #2 decision (S-band control; agent
   recommendation: Sentinel-1 C-band via CDSE) is needed before the
   L-vs-control delta can run live.
3. Push protocol (unchanged): token at `/home/z/my-project/.ghtoken`
   (never committed; one-shot git credential helper; value-scan
   `git grep -l -F "$(cat /home/z/my-project/.ghtoken)" $(git rev-list --all)`
   must output nothing before every push). `ci` workflow must stay green
   after each push (matrix 3.11+3.12).
4. Tests must stay 41/41 under BOTH plain `pytest` and `python -m pytest`
   (`tests/__init__.py` + `pythonpath=["src","."]` guarantee this), then
   re-run the audit (`subterra-sar audit`).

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
