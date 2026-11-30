# SUBTERRA-SAR AGENT MEMORY — CROSS-ROUND HANDOFF
> **Purpose:** durable mission memory so the next agent session can resume
> without loss. This file + the repository ARE the memory (conversation
> context does not persist). Last updated: 2026-11-30 UTC (research round 7:
> same-pass L/S delta_sigma_sub COMPUTED; Gate 2.5 live on real GLO-30;
> compact-pol CRNA reader; S-band prior re-estimate; 106/106 tests).

## 0. ROUND 7 (2026-11-30) — WHAT HAPPENED (read this first)

Sandbox recycled at session start (.git wiped AGAIN): rebuilt per §5 gotcha
(git init + fetch origin + mixed reset; working tree matched origin
exactly — 51 "modifications" were mode-only 100644→100755 from the
checkpoint repo; `git config core.fileMode false` disables that noise).
Credential files survived at /home/z/my-project/.{ghtoken,edl_token,
bhoonidhi_creds} (chmod 600, repo-external, never committed).

| Item | Result |
|---|---|
| **Same-pass L/S delta_sigma_sub (§3.2 THE deliverable)** | `tools/ls_delta_sigma.py` + `state/ls_delta_round7.json`: L2 033_164_D_075 DHDH (2026-10-23T14:05:21, streamed from SANDBOX via EDL bearer route, 5000×5000@10 m, valid 0.79) + S2 033_164_D_075 CRNA (14:05:20, Bhoonidhi artifact, compact-pol) — same pass 1 s apart over course subwindow (70.30,27.20). Both block-mean 2×2→20 m mission grid; Refined-Lee; background match (dimmest tercile) offset −3.523 dB; Δσ_sub p50 +1.40 / p95 +4.52 / p99 +6.51 dB. **Honest no-detection: 123 raw Frangi components, ALL <1.5 km spurs → 0 candidates ≥2 km at calibrated thresholds** (blueprint min_contrast 4 dB etc.). Plate: outputs/figures/thar_course_ls_samepass_delta_plate_300dpi.png |
| **Compact-pol CRNA reader fix (§3.1)** | CRNA products carry **RHRH/RHRV/RVRV** covariance terms, NOT HHHH/HVHV (h5_tree_sample in round-6 json). `resolve_pol_paths()` in ingest/asf_stream.py maps RHRH→HH, RHRV→HV, RVRV→VV, pol_mode="compact" recorded in subtile NPZ + round json (TDD, 6 tests, tests/test_compact_pol_reader.py). Re-run Actions 46446027433 (on fixed head 52120ce): **BOTH CRNA granules extracted OK** (033: 5000×5000 course + 7935×4211 AOI; 034: 2500×2500 course — partial coverage). Artifacts landed in data/bhoonidhi/ |
| **Gate 2.5 dune-crest azimuth alignment (§3.3)** | `discovery/dune_orientation.py` (TDD, 21 tests): multi-scale GST (σ_g 45 m, windows 500/1000/2000/4000 m, per-px max-coherence scale, coherence/relief validity), station stats (100 m stations, ±150 m az fit, 300 m buffer axial median, bimodal min-over-modes, f10/f15, weighted mean Δ), crest-skeleton + sweep-band crossing discriminator, periodic-family check (across-dune spacing + ALONG-corridor flatness — field periodicity alone is ALWAYS true on dunes!), scored rule (REJECT Δ≤10∧f15≥0.70∧len≥1.5λ; SOFT 10-25 → crossing/periodicity/keep; ABSTAIN coverage<0.6/no field). Slot between GATE2 and GATE3 in run_four_gates (name kept). **CRITICAL GOTCHA: np.gradient rows point SOUTH — negate row gradient or every azimuth rotates 90°** |
| **Gate 2.5 LIVE wiring + real GLO-30 field** | `ingest/glo30.py` (TDD, 6 tests): bucket layout is FLAT (`s3://copernicus-dem-30m/Copernicus_DSM_COG_10_N27_00_E070_00_DEM/...tif`, NO release prefix — registry docs' `2021_1/` does NOT exist). Sandbox S3 egress WORKS (anonymous). Live field over course window (N26+E070+N27+E070 tiles, UTM42N@30 m, 1679×1669): **2.51 M valid px (89.5%), single crest mode 20.25° (NNE-SSW), wavelength 3838 m, median relief 23.2 m, 172 crest skeleton lines**, elevation 75-246 m. Products: state/glo30_orientation_stats.json + data/glo30/orientation_field_coursewindow.npz + plate. Orchestrator: run_live_scan(build_glo30_field=False opt-in) → ctx.dune_orientation_field; CLI `--glo30-field`; live_scan.yml input glo30_field default true |
| **S-band prior re-estimate ([UNVERIFIED] resolved)** | Real DHNA 036_113_A_015 course window (450 MB subtile): scene median **−13.57 dB** (~4 dB ABOVE the −18 dB prior); fixed S<−16 dB indicator flags **21%** (vs intended 2-3%). Refined-Lee compresses the tail (filtered p1 −17.8) → live indicator = **filtered-scene 2.5th percentile** (−17.39 dB → 2.5%). Both fractions recorded in every output. state/sband_dhna_inscene_stats.json + DHNA plate |
| Site + cert + manifest | site/index.html: round-7 section (renumbered), 3 new plates, badges 104→106 tests; audit cert "## 1c. Round-7 records" (manifest round7 key, TDD 2 tests); run_manifest.json round7 merged |
| Tests | **106/106 green** (71 → +21 gate2.5 +6 compact-pol +6 glo30 +2 cert), both plain pytest AND python -m pytest; CI green on pushed head 52120ce |

## 1. WHAT ROUNDS 1-6 COMPLETED (condensed; details in git log + §1b/§1c)

| Phase | Status | Evidence |
|---|---|---|
| 1-5 + live round | DONE | Repo structure, TDD-first (red state captured), synthetic validation (MC p=9.99e-4, depth 1.8 m recovered), 3-target live scans (honest no-detections), catalog + plates + LaTeX preprint paper/main.pdf |
| Research round (2026-11-29) | DONE | Literature review 31 refs (docs/literature_review.md); network probe (state/anonymous_access_probe.*: URS blackholed from sandbox, bearers OK); DHDH dual-pol + EDL fs-session streaming; live_scan.yml; issues #1-#4 |
| Round 6 (2026-11-30) | DONE | Bhoonidhi S-band census 31/31 Online (PR #5); same-pass L+S pairs discovered; course-informed subwindow 70.30,27.20 (Kar 2020 Saraswati course, docs/paleochannel_course.md); 3-target live scans 0 detections; citation fix (Monika, Govil & Thakur 2022, doi:10.1016/j.asr.2022.03.036); Pages site enabled + deployed |
| Round 6.5 (this session, 2026-11-30 pm) | DONE | .git rebuild after recycle; Pages verified live (200); bhoonidhi-sband artifacts 46435088087 (DHNA OK; CRNA failed pre-fix) + 46446027433 (both CRNA OK post-fix) fetched + landed |

## 2. EXACT BLOCKERS (updated round 7)

1. ~~S-band control channel~~ RESOLVED (Bhoonidhi census + compact-pol reader + same-pass subtiles all in data/bhoonidhi/).
2. Settlement/irrigation masking for the GLO-30 field (course doc §5a) —
   needs OSM/IGNP vectors; Overpass unreachable from sandbox; DEFERRED (the
   field's coherence+relief validity mask already drops weak-texture areas).
3. Gate 3 NDVI: Sentinel-2 needs CDSE OAuth (issue #4-adjacent) — live runs
   record UNAVAILABLE honestly.
4. No VLM API key → Gate 4 deterministic surrogate (always logged).
5. **THE SCIENCE RESULT SO FAR: no ≥2 km candidates anywhere at calibrated
   thresholds** (3 L-only targets round 6 + same-pass L/S delta round 7,
   course window). Δσ_sub p99 is only +6.5 dB over a 50 km window — real
   L>S anomalies exist but are short/patchy at 20 m. Next levers below.

## 3. WHAT THE NEXT AGENT MUST DO (in order)

1. **Widen the L/S delta search**: (a) run stage-l + stage-delta of
   tools/ls_delta_sigma.py over the BACKUP window (70.35,26.95 — course doc
   §3) and the 034_164_D_075 pair (2026-11-04/16 — 24-day L pair exists);
   (b) try the AOI-bbox subtiles (already on disk for L? NO — L subtile is
   course-window only; stream L over AOI bbox via the same bearer route,
   half_m ≈ 39.7 km) paired with the S2 033/034 aoi_bbox subtiles (on disk).
2. **Lower-threshold sensitivity sweep (honest, recorded)**: re-run Frangi
   with min_candidate_length_km 1.0 and percentile 99.0 on the existing
   delta maps; report components as SUB-THRESHOLD (never as candidates) —
   the catalog stays zero-fabrication; the sweep goes in state/ as a
   sensitivity record.
3. **Gate 2.5 on real candidates**: as soon as ANY candidate ≥2 km exists,
   ctx needs dune_orientation_field (load data/glo30/orientation_field_
   coursewindow.npz; crest lines via crest_skeleton_lines(field)) — the
   real field (mode 20.25°, λ 3.8 km) makes Δ≈20-45° channels separable
   from Δ≈0-10° interdunes.
4. **Temporal persistence on the delta map**: pair 033 (10-23) + 034 (11-04)
   + 035 (11-16) L granules; delta stack → persistence gate (blueprint).
5. Push protocol UNCHANGED: token at /home/z/my-project/.ghtoken (push via
   `git -c http.extraheader="AUTHORIZATION: basic $(printf
   'x-access-token:%s' $PAT | base64 -w0)"` — the credential-helper route
   FAILED this session: "No such device or address"); value-scan ALL
   commits (PAT + JWT + Bhoonidhi password) before EVERY push; ci green
   (106/106); plain pytest AND python -m pytest.
6. Rotate ALL secrets at mission end (PAT + EDL JWT + Bhoonidhi creds were
   pasted in chat).

## 4. KEY PATHS

- Repo root: /home/z/my-project/subterra-sar/ (GitHub:
  https://github.com/namandhakad712/Subterra-SAR, main == pushed head)
- Round-7 L/S record: state/ls_delta_round7.json; tool:
  tools/ls_delta_sigma.py (--stage l | delta | all)
- GLO-30 field: state/glo30_orientation_stats.json,
  data/glo30/orientation_field_coursewindow.npz,
  scripts/glo30_orientation_field.py
- S-band subtiles: data/bhoonidhi/ (033 CRNA + 034 CRNA + 036 DHNA, each
  course + aoi_bbox + manifests); round jsons:
  state/bhoonidhi_sband_round.json (46435088087: DHNA OK/CRNA failed)
  + state/bhoonidhi_sband_round_run46446027433.json (both CRNA OK)
- S-band stats: state/sband_dhna_inscene_stats.json
- Run manifest (round7 merged): state/run_manifest.json; audit cert:
  catalog/AUDIT_CERTIFICATE.md (## 1c)
- Site: site/index.html → https://namandhakad712.github.io/Subterra-SAR/
  (deploy workflow: pages.yml, workflow-build from main /)
- Deliverables copy: /home/z/my-project/download/subterra-sar-deliverables/
  (STALE — does NOT contain round-7 outputs; refresh before final handoff)

## 5. TECHNICAL NOTES / GOTCHAS (cumulative; round-7 additions marked R7)

- R7: np.gradient rows point SOUTH: negate the row gradient before the GST
  outer products, else Jxy flips sign and EVERY azimuth rotates 90°.
- R7: rasterio/GDAL row-0-north convention: synthetic fixtures must render
  north-up rows or reproject mirrors the pattern (az 45° → 134°).
- R7: GLO-30 bucket keys are FLAT: s3://copernicus-dem-30m/<tile>/<tile>.tif
  (NO 2021_1/ release prefix — the registry docs are wrong for this bucket).
- R7: the fixed S<−16 dB indicator flags 21% of the real filtered scene;
  use the filtered-scene 2.5th percentile (blueprint intent 2-3%).
  Refined-Lee COMPRESSES the dB tail (native p1 −22.4 → filtered p1 −17.8).
- R7: real L2 GCOV 4005 DHDH granules post at **10 m** native (not 20 m) —
  the live pipeline's block-mean to 20 m is correct and MUST be mirrored
  by any new tool (block_mean 2×2 + _axis_block_mean coords + valid fill).
- R7: Gate 2.5 periodicity: a dune FIELD is always periodic — the check
  must ALSO require the candidate to lie in a flat along-axis corridor
  (along_std/across_std ≤ 0.35); crossing-fraction denominators must be the
  candidate's own sweep band (~300 m), not a wide neighborhood.
- R7: MultiEdit is NOT always atomic in this environment — verify each
  edit landed (rg the file) before assuming.
- Refined-Lee guide (pol span) only for edge selection (round-6 rule);
  HV contrast must EXCEED HH for rough beds; Frangi 99.5th pct is
  rank-based (injected features ≪0.5% of pixels); MC p=(1+c)/(N+1).
- NISAR Thar L granules are DHDH; S2 CRNA are compact-pol (RHRH→HH);
  S2 DHNA are true dual-H. EDL streaming needs the bearer fs
  (open_https(fs=build_edl_bearer_fs(...)) — WORKS from the sandbox);
  api.asf.alaska.edu DNS fails; alias api.daac.asf.alaska.edu works;
  NISAR .h5 ≈ 6.2-12.6 GiB — byte-range subtiles only.
- Sandbox recycle can DELETE subterra-sar/.git: rebuild = git init -b main;
  git remote add origin <url>; fetch origin main; git reset origin/main
  (mixed, keeps tree); git config core.fileMode false (checkpoint repo
  chmods +x); commit; value-scan; push via extraheader (helper route dead).
- numpy scalars must be cast to python before json.dump (_jsonify);
  cmr_granule_query never raises (injectable request_fn).

## 6. GITHUB STATE

- Repo LIVE: https://github.com/namandhakad712/Subterra-SAR (main branch;
  round-7 commits pushed: be8d8d3 gate 2.5, 52120ce compact-pol — plus
  UNPUSHED round-7 tail: glo30 module+field, orchestrator/CLI/workflow
  wiring, ls_delta tool+record, plates, site, cert, manifest, memory —
  PUSH AT END OF ROUND per §3.5 protocol).
- CI green on 52120ce (python -m pytest, 3.11+3.12 matrix). Pages
  deployed from 4031eda (round-6 site) — REDEPLOYS on push of site/ +
  pages.yml (round-7 site changes trigger a new deploy).
- Workflows: ci.yml, live_scan.yml (glo30_field input default true),
  bhoonidhi_sband.yml, pages.yml. Repo secrets: EARTHDATA_USERNAME/
  PASSWORD/TOKEN, BHOO_USERNAME/PASSWORD (libsodium-sealed via API).
- MCP plugin `rankify-ai` has READ access; real pushes via PAT + git CLI
  (extraheader). Fine-grained PAT expires 2027-01-28; ROTATE at end.

## 7. MISSION INVARIANTS (still binding)

Zero fabrication / 100% provenance; memory-bounded byte-range streaming
(≤0.5° subtiles); adversarial falsification before any catalog entry;
sidecar manifests with UTC+SHA-256+seed+EPSG+software hash on every
artifact; honest no-detection records (the catalog stays EMPTY until a
candidate survives every gate at the calibrated thresholds).
