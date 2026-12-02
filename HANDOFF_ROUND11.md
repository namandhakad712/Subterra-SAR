# HANDOFF — ROUND 11 (Local Swarm)

Written 2026-12-02, immediately after the round-10 finalize commit. Every number
below is verified against the repo at `4e32c15` — not from memory. Round-10's
execution record is `state/round10_record.json` (authoritative); this handoff
only summarises it and states what round 11 must do next.

---

## 1. Round-10 completion state (EXACT)

- **HEAD**: `4e32c15` — "Round 10: complete Gate-4 review (8/8 chips inspected,
  all rejected); freeze the Delta-sigma gradient-edge rule". History:
  `c8e921e` (fusion + review infra) → `f895ea9` (provenance manifests) →
  `078faf2` (cross-date test) → `f15c264` (live Gates 1-3) → `4d0cd1f` (config
  hygiene) → `4e32c15` (Gate-4 completion + docs).
- **Tests**: **213 passed** (`python -m pytest -q`, ~3.5 min,
  `outputs/pytest_report.txt`).
- **Live verified catalog**: **6 features**, unchanged. All six still carry
  `depth_estimate_m: null`; the round-10 additions to the catalog file are
  descriptive only (`contrast_model`, `contrast_property_semantics`).

### Priority 1 — same-pass L+S on Thar `164_D_075` (EXECUTED, honest zero)

Pair: L2 `034_164_D_075` QPDH + S2 `034_164_D_075` CRNA, both
`2026-11-04T14:05:21Z`, course subwindow `70.176E / 27.208N`, 50 km box,
EPSG:32642.

Funnel: **286 raw components → 11 candidates → 3 rejected by live Gate 3
(3-yr-max NDVI > 0.18) → 8 screened, all MC-significant (p = 0.000999) → 0
verified**. Gate inputs that actually ran: slope **OK** (GLO-30), NDVI **OK**
(p99 0.6284), precipitation **OK** (Open-Meteo). Gate 1 **FAILED**: every
Overpass mirror was unreachable, so the infrastructure cross-check is INCOMPLETE
and the geometry-only straightness test applied. `gate_completeness` records
`n_incomplete_inputs = 11` — a missing product is never a pass value.

Gate 4 (real multimodal, not a surrogate): reviewer `agnes/agnes-3.0-flash` via
DSH `read_image`; **8 of 8 chips individually inspected, 6 panels each**, and
**all 8 rejected** as interdune-corridor / scene-scale Δσ gradient-edge
artefacts — C981, C1119, C1256, C1360, C1493, C1872, C2606, C3031
(`state/gate4_visual_review.jsonl`, chips in `outputs/chips/round10_034/`).
C3031 is the decisive case: **+7.58 dB, SI 1.24, 2.12 km — fully inside the
round-9 band — and still a gradient-edge artefact.**

Cross-date check (033, 12 days earlier): the identical fusion yields **0
candidates**, so every overlap is 0. Recorded as
`CROSS_MODE_EXPLORATORY`, **not** a temporal falsification: 033 is `DHDH` and
034 is `QPDH`, and the in-band indicator fraction differs 4× (0.055 vs 0.150).

### Priority 2 — Bhoonidhi S-band + burial depth (EXECUTED, no depth published)

- **Kutch** `041_A_014`: S-band DHNA `034_041_A_014` (2026-10-27) downloaded
  (12.5 GB, resumable Range/206). At C049/C596 the L−S Span differential is
  **≈1.0 dB median**, with only **3.6 % / 4.8 %** of pixels inside the 3.5-9.5 dB
  penetration band. The formula returns **0.19 m**, flagged
  `DIFFERENTIAL_OUTSIDE_PENETRATION_BAND`; the catalog depth stays **null**.
- **Wadi Howar** `151_D_079`: Bhoonidhi answers the STAC search with its
  documented zero-result response (HTTP 404 `NO RESULTS FOUND`) while control
  bboxes (Thar, Kutch, central India) return granules in the same session — so
  that is **no coverage**, recorded as such. Its 4 features keep depth null.
- `state/depth_inversion_round10_kutch.json`,
  `state/bhoonidhi_sband_census.json`.

### Agent 8 / Agent 7

- 4-tier store initialised at `state/memory/`; round-10 run appended to the
  episodic tier (`round10_samepass_ls`, 286 → 11 → 8 → 0 verified).
- **Open rules carried into round 11: `R10M10`, `R10M15`, `R10M18`** (new).
- Agent 7: 1/4 literature bounds verified from bibliographic metadata; Schaber
  1986, McCauley 1986 and the Kar 2020 Saraswati course remain UNVERIFIED
  pending full-text extraction (`docs/verified_claims.jsonl`).

## 2. What round 10 actually established (do not re-litigate)

1. **Amplitude clipping is not a confound filter** (`R10M18`). A scene-scale Δσ
   brightness gradient produces Frangi ridges whose mean |Δσ| lands *inside*
   any amplitude band, and such a ridge also satisfies the sinuosity bound. All
   8 round-10 survivors — including an in-band +7.58 dB one — were gradient
   edges or dune-parallel corridors.
2. **L-only verification is a susceptibility surrogate, not penetration**
   (`R10M10`). Kutch's L-only 6.3-7.2 dB contrast has no matching L−S
   differential (~1.0 dB) on the same-date S-band granule.
3. **A cross-mode second date cannot serve as the temporal gate** (`R10M15`).
   The L cadence for `164_D_075` is 033 / 034 / 035 (all QPDH-class products in
   the fetched window); `036` exists only in S-band. Same-mode dual-band
   persistence is therefore still **UNAVAILABLE**.
4. **A missing product must never become a pass** (`R10M17`, closed): gates now
   emit `inputs` + `INCOMPLETE_INPUTS`.
5. **Abstention is not a verdict.** Round 10 closed Gate 4 at full coverage
   precisely so the record would not read "6 unverified" as "6 maybe passes".

## 3. Round-11 priorities

### PRIORITY 1 — Build and test a Δσ gradient guard (the direct answer to R10M18)
- Insert a **large-scale background subtraction** (e.g. ≥20 km Gaussian /
  plane fit, or a local z-score against a background annulus) on the Δσ field
  *before* Refined-Lee / Frangi / MAD — or, equally acceptable, require a
  candidate's contrast to hold on **both sides** of the ridge.
- **Acceptance is two-sided and must be reported either way**:
  (a) the 8 known round-10 artefacts must **vanish** (re-run the 034 fusion and
  compare candidate ids), and (b) the **Wadi Howar positive control must still
  recover 4/4 at p < 0.001**. If the guard kills the positive control, it is
  not a gate — report the negative result and stop; do not tune until it passes.
- Pin with a dedicated test (e.g. `tests/test_delta_gradient_guard.py`) and
  record the guard's parameters in the audit certificate.

### PRIORITY 2 — Restore Gate 1 (OSM) so infrastructure cannot hide
Every Overpass mirror was down for the whole round, leaving the only
infrastructure check an `INCOMPLETE_INPUTS` note. Options: an offline OSM
extract clipped to the three AOIs, a different Overpass instance with retry +
backoff, or a cached snapshot. Until Gate 1 runs for real, no Thar candidate can
be called infrastructure-free.

### PRIORITY 3 — Decide the temporal gate honestly (R10M15)
Build a cadence table for `164_D_075`, `041_A_014`, `151_D_079`: L granule id,
product mode, date, **and whether a same-pass S-band granule exists for that
date**. The gate needs one L same-mode pair **with** S-band on both dates. If
035 provides it, run it; if not, record `UNAVAILABLE` with the census as
evidence. Do not substitute a cross-mode comparison.

### PRIORITY 4 — Harden Gate 4 into an ensemble
Two independent reviewers (unblinded order randomised), a verdict counted only
when both agree, disagreements logged as `CONFLICT` rather than silently
averaged. The reviewer, prompt hash, per-chip verdicts and both SHA-256s stay in
the JSONL trace.

### PRIORITY 5 — Depth policy stays frozen
Publish `depth_estimate_m` only when the differential is inside the 3.5-9.5 dB
band on **at least two dates** and both are same-mode. Otherwise null with the
reason. The Kutch 0.19 m stays suppressed; the 3 Wadi Howar features stay
coverage-less.

### Optional (only after P1-P3 are honest)
Cloude-Pottier H/α on the QPDH 034 granule; S2 SWIR B11/B12 clay ratios over the
6 catalog footprints.

## 4. Guardrails (binding)

1. Stage explicit paths only; print `git diff --cached --name-only` before every
   commit and run the exact-value secret scan (`.env`, `.edl_token`,
   `.bhoonidhi_creds` are untracked, gitignored, never printed).
2. **Do not push** without explicit approval; commits stay local.
3. Every round: red test first, then green; update `AUDIT_CERTIFICATE.md` +
   `state/run_manifest.json` + `state/round10_record.json`-equivalent; full
   suite green before commit.
4. Do not loosen a frozen round-9 invariant (band-pass, geometry, masks,
   same-mode pairing, mining grid) without a new calibration round and the Wadi
   Howar positive control at p < 0.001 on 4/4 segments.
5. Zero hallucination: absent data is reported absent; abstention is not a pass;
   a formula value outside the physical band is not a depth.

## 5. Entry checklist (run before Priority 1)

```powershell
git log --oneline -1                 # expect 4e32c15
git status --porcelain -uall         # expect clean
python -m pytest -q                  # expect 213 passed
python -c "import json;print(len(json.load(open('catalog/verified_anomalies.geojson',encoding='utf-8'))['features']))"  # expect 6
python -c "import json;r=json.load(open('state/round10_record.json',encoding='utf-8'));print(r['gate4_visual_review']['verdicts'], r['memory_store']['open_rules'])"  # expect {'reject': 8} ['R10M10','R10M15','R10M18']
```
