# HANDOFF — ROUND 10 (Local Swarm)

> **STATUS: EXECUTED 2026-12-02 (commit `4e32c15`).** This file is kept as the
> round-10 instruction of record. Its outcome — funnel, Gate-4 verdicts, the
> Kutch/depth negative and the Wadi Howar coverage absence — is authoritative in
> `state/round10_record.json`; the next round's instruction is
> `HANDOFF_ROUND11.md`. Two items below were superseded during execution: Gate 4
> is now a **real multimodal** reviewer (not the surrogate noted in §3.3), and
> the round-9 suite count (142) is now 213.

Written 2026-12-01, immediately after the round-9 restore. Repo lives at `/home/z/my-project/subterra-sar` (own `.git`, branch `main`, origin `https://github.com/namandhakad712/Subterra-SAR`). Every number below is verified against the repo at commit `c6898bf012fcf5cc7f318beee6c072600f9bd47e` — not from memory.

---

## 1. Round-9 completion state (EXACT)

- **HEAD**: `c6898bf` — "Round 9: purge man-made dihedral reflectors + straight embankments; Wadi Howar positive control RECOVERED" (parent `6bb03da` = round 8).
- **Tests**: **142/142 passing** (`python3 -m pytest -q`, offline suite, ~67 s).
- **Live verified catalog**: **6 features** in `catalog/verified_anomalies.geojson`, every one GATE1–GATE4 passed, MC confidence 0.999001 (`p_value = 0.000999`):

| candidate_id | target | sinuosity | mean delta_sigma_sub (dB) | length (km) | width (m) |
| --- | --- | --- | --- | --- | --- |
| kutch_northern_margin-LIVE-C049 | Kutch | 1.1867 | 7.18 | 2.502 | 161.3 |
| kutch_northern_margin-LIVE-C596 | Kutch | 1.4893 | 6.29 | 2.702 | 80.8 |
| sahara_selima_wadihowar-LIVE-C1220 | Wadi Howar | 1.2506 | 6.39 | 6.801 | 98.3 |
| sahara_selima_wadihowar-LIVE-C1430 | Wadi Howar | 1.4134 | 6.78 | 3.198 | 63.4 |
| sahara_selima_wadihowar-LIVE-C1808 | Wadi Howar | 1.1713 | 6.77 | 2.668 | 71.3 |
| sahara_selima_wadihowar-LIVE-C2325 | Wadi Howar | 1.6617 | 6.93 | 3.626 | 53.6 |

- **Wadi Howar positive control: RECOVERED** — 4 verified features on the documented lower wadi (subwindow 30.70E / 18.15N; Nile mouth 30.741E / 18.199N; Gala Abu Ahmed 30.949E / 18.057N): 316 raw components -> 5 candidates -> 4 verified, all in-band 6.39–6.93 dB, SI 1.17–1.66, DHDH<->DHDH 24-day temporal persistence TRUE. Executed L-band pair (`state/run_manifest.json` -> `round9.same_mode_pairs`): **"151_D_079 2005 DHDH 2026-10-22 <-> 2026-11-15 (24 d)"**.
- **Kutch**: 2 verified on **"041_A_014 4005 DHDH 2026-10-27 <-> 2026-11-20 (24 d)"** — C049 (round-8, retained) + C596 (round-9 frozen re-run detection; supersedes C443).
- **Thar: honest ZERO in L-only mode** on **"164_D_075 4005 DHDH 2026-10-23 <-> 2026-11-16 (24 d)"** (cross-mode QPDH 2026-11-04 correctly SKIPPED): 229 raw -> 0 verified. The round-8 "+17.4..+18.9 dB" same-pass fusion candidates were surface dihedral reflectors (IGNP canal lining / border fencing / OSM-missing farm walls), correctly purged by the round-9 band-pass. Honest zero is a valid, expected outcome on a fully-masked dune sheet.
- **Purge records**: `catalog/round9_purged_false_positives.geojson` (C474/C671 ruler-straight SI 1.016/1.019; C266 dSig 11.33 dB > 9.5 dB ceiling); gate-1 corrections log `state/live_audit/kutch_northern_margin_round9_gate1_geometry_corrections.jsonl`.
- **Audit + plates**: `catalog/AUDIT_CERTIFICATE.md` section **1e**; run records `state/run_manifest.json` (`round9` key); 300-DPI plates + gate funnels in `outputs/figures/` (thar coursewin, kutch, sahara_selima_wadihowar live).
- **Open gap (round-10 Priority 2)**: all 6 features carry `depth_estimate_m: null` with `depth_model: "UNAVAILABLE - delta_sigma_sub not observable (S-band grids absent from granule)"`.
- History note: the first round-9 push `52fcb6e` mistakenly rooted the agent sandbox working directory at the repo root; it was dropped from history by force-push and `c6898bf` re-roots the identical round-9 tree (diff vs the nested copy: 0 files). No credential was ever exposed (exact-value scan over every pushed file).

## 2. Frozen round-9 invariants (DO NOT LOOSEN without a new gate-calibration round)

Authoritative values: `configs/targets.yaml` + the enforcing modules.

1. **Dihedral band-pass** (`src/subterra_sar/physics/decomposition.py`) — keep only `3.5 dB <= |delta_sigma_sub| <= 9.5 dB` (Schaber et al. 1986 dry-sand penetration band) AND `L-HH <= -8.0 dB`; applied to the two-sided Refined-Lee-filtered contrast BEFORE MAD z-scores and BEFORE the Frangi 99.5th-pct threshold. Anything brighter than -8 dB HH is a man-made dihedral, not a buried channel.
2. **Natural-river geometry** (`src/subterra_sar/discovery/topology_miner.py`) — `min_sinuosity: 1.15` + non-zero curvature variance (`min_curvature_std_deg: 0.05`) + collinearity bound (`min_rms_perp_dev_m: 15.0`); gates: `straight_sinuosity: 1.15`, `straight_width_cv: 0.12`. Ruler-straight digitizations stay within ~1 px / 15 m RMS of their best-fit line (measured: 6.6 m on rejected embankments vs 39+ m on true channels).
3. **Scene masks** (`configs/targets.yaml`, `src/subterra_sar/ingest/glo30.py`, `src/subterra_sar/ingest/auxdata.py`):
   - Thar: GLO-30 `elevation_band_m: [75.0, 150.0]` (only the sand-buried lowland; the exposed > 150 m limestone plateau is masked out) + `easting_band_km: [605.0, 628.0]` (western sand-sheet corridor; subwindow re-centred at 616.5 km) + `max_ndvi: 0.18`.
   - Kutch: `min_elevation_m: 3.0` (open tidal/mudflats below 3 m masked) + `detrend_range_ramp: true` with scene-median dB restore + `max_ndvi: 0.18`.
   - NDVI at both India targets uses the **3-YEAR-MAXIMUM** Sentinel-2 NDVI (single-date misses fallow blocks); retained terrain must be <= 0.18.
   - Sahara: `max_ndvi: 0.06` (hyperarid).
4. **Strict same-mode temporal pairing** (`src/subterra_sar/orchestrator.py`, `mode_bearing_id` helper) — DHDH<->DHDH or QPDH<->QPDH only; cross-mode pairs forbidden. CMR entry ids are opaque provider ids (e.g. `G4410701879-ASF`) — the radar-mode token lives in the granule URL. CMR search `page_size = 200` (the API default 10 silently truncates and starves pairing).
5. **Mining grid (positive-control-calibrated)** — `frangi_sigmas: [1, 2, 4, 8, 16, 32, 64]` (round-9 extension: Thar western-sand-sheet buried channels only assemble at 640–1280 m scales), `threshold_percentile: 99.5`, `min_candidate_length_km: 2.0`, `min_contrast_db: 4.0`, `max_sinuosity: 2.8`.

**Re-verify before any round-10 work: `python3 -m pytest -q` must report 142 passed.**

## 3. Round-10 local swarm priorities

### PRIORITY 1 — True same-pass L+S dual-band fusion on Thar, WITH the round-9 gates active
- Pair (same satellite pass, 2026-11-04T14:05:21): L2 `034_164_D_075` 2005 QPDH + S2 `034_164_D_075` 2500 CRNA.
- Tracked local manifests: `data/live/NISAR_L2_PR_GCOV_034_164_D_075_2005_QPDH_A_20261104T140521_20261104T140556_P05036_N_F_J_001_course_subwindow_subtile.npz.manifest.json` and `data/bhoonidhi/NISAR_S2_PR_GCOV_034_164_D_075_2500_CRNA_A_20261104T140521_20261104T140558_P00500_M_F_I_001_course_subwindow_subtile.npz.manifest.json`. NOTE: the `.npz` subtiles themselves are gitignored and currently NOT on disk (the data dirs hold manifests only) — re-ingest both subtiles first (L2 via EDL bearer token at `.edl_token` OUTSIDE the repo; S2 via Bhoonidhi creds at `.bhoonidhi_creds`).
- Run the native co-registered `delta_sigma_sub = 10*log10(L_HH) - 10*log10(S_HH)` over the course subwindow (70.176E, 27.208N) WITH the round-9 gates ALL ACTIVE: 3.5–9.5 dB dihedral cap, L-HH <= -8 dB, < 150 m elevation sand-basin mask, easting 605–628 km, 3-yr-max NDVI <= 0.18, same-mode pairing guard. **This combination has NOT yet been run**: round-7/8 ran L+S fusion WITHOUT the round-9 band-pass/masks (`state/ls_delta_round7_034pair.json`, `state/ls_delta_round8_034pair_mc.json`), and the round-9 frozen re-runs were L-only DHDH.
- Tooling: `tools/ls_delta_sigma.py` (same-pass fusion), `src/subterra_sar/physics/decomposition.py` (band-pass), orchestrator same-mode guards.
- Honest zero is an acceptable result — report the funnel either way.

### PRIORITY 2 — Bhoonidhi S-band for Kutch + Wadi Howar -> dual-band burial-depth inversion for all 6 features
- Download S-band (ISRO Bhoonidhi; client `src/subterra_sar/ingest/bhoonidhi.py`, driver `tools/bhoonidhi_sband_round.py`; Actions fallback `.github/workflows/bhoonidhi_sband.yml` with `BHOO_USERNAME` / `BHOO_PASSWORD` secrets; client-side rate limits: auth 20/h, search 3/s, download 2/min — credentials never logged):
  - Kutch frame **`041_A_014`** — to pair with the verified L-band pair "041_A_014 4005 DHDH 2026-10-27 <-> 2026-11-20" (C049, C596).
  - Wadi Howar frame **`151_D_079`** — same frame as the verified L-band pair "151_D_079 2005 DHDH 2026-10-22 <-> 2026-11-15" (C1220, C1430, C1808, C2325). Housekeeping: the `configs/targets.yaml` sahara `subwindow_basis` still carries the earlier planning note "frame 057_A_010"; the executed pair per `run_manifest.round9.same_mode_pairs` is 151_D_079 — reconcile that comment.
  - Caution: `state/bhoonidhi_sband_census.json` covers ONLY the Thar AOI (31/31 Online=Y). Kutch / Wadi Howar S-band availability is NOT yet probed — run an honest census for both AOIs first (record Online=N / absence honestly if so), and verify each granule footprint covers the respective subwindow before pairing.
- Then populate `depth_estimate_m` for ALL 6 verified features via the dual-band burial-depth inversion **`d = |delta_sigma_sub| * delta_p / 17.37`** (two-way dry-sand attenuation; `eps'' = 0.012`; `delta_p` = L 3.18 m, S 1.24 m — physics constants in `configs/targets.yaml`). Record per-feature provenance (granule ids, mode pair, eps'' assumption); update catalog + `catalog/AUDIT_CERTIFICATE.md` + `state/run_manifest.json`.

### PRIORITY 3 — Advanced corroboration stack
1. **Cloude-Pottier H/alpha decomposition** for QPDH granules (start with the Thar 034 pair from Priority 1): entropy H + alpha angle per verified footprint -> surface / dipole / volume scattering classes; cross-check against quad-pol `D_vol = L_HV / (L_HH + L_VV)` and the DHDH surrogate `D_vol_dp = 2*L_HV / (L_HH + 2*L_HV)`.
2. **Sentinel-2 SWIR clay/moisture corroboration** (B12/B11/B8A ratios) over each verified feature footprint; the multi-year NDVI stack in `src/subterra_sar/ingest/auxdata.py` is the ingestion template.
3. **Real multimodal Vision-Language inspection in Gate 4** — replace the deterministic surrogate reviewer when an API key is available; ALWAYS log which reviewer ran (model, prompt hash, per-chip verdicts) in the gate trace; current surrogate record: `state/gate4_vlm_live_review.md`.

## 4. Guardrails (binding — learned the hard way on 2026-12-01)

1. Git operations ONLY inside `/home/z/my-project/subterra-sar`. NEVER `git init` / `git add -A` / commit / push at `/home/z/my-project` — that is the sandbox snapshot repo, and rooting a commit there is exactly what produced the `52fcb6e` incident.
2. Stage explicit paths only (`git add HANDOFF_ROUND10.md`), and print `git diff --cached --name-only` before EVERY commit — verify the staged set. Credential files (`.ghtoken`, `.edl_token`, `.bhoonidhi_creds`, `.env`) live OUTSIDE the repo and are untracked + gitignored everywhere: never commit, never print, never persist them in remote URLs (push via a one-off tokenized URL; keep `origin` clean).
3. Every round: TDD red first, then green; update AUDIT_CERTIFICATE + run_manifest + plates/funnels; full suite green before push; zero-hallucination / 100%-provenance — the live catalog stays fabrication-free.

## 5. Entry checklist (run before starting Priority 1)

```bash
cd /home/z/my-project/subterra-sar
git log --oneline -2          # expect c6898bf on top of 6bb03da
git status --porcelain -uall   # expect clean (this handoff committed)
python3 -m pytest -q           # expect 142 passed
python3 -c "import json; print(len(json.load(open('catalog/verified_anomalies.geojson'))['features']))"  # expect 6
```
