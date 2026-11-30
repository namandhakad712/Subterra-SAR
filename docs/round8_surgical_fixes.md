# Round 8 — surgical fix directive: polarity, swath masking, S-band fusion

User directive (2026-11-30, visual audit of the round-6 plates): a
prominent ~50 km sinuous channel is visible in Thar L-HH panel (a) (frame
164_D_075) and Kutch panel (a) (frame 041_A_014), yet Agents 3/4 reported
0 detections. Root causes and fixes, all TDD (tests first, red state
captured in state/tdd_red_{polarity,bridging}.txt):

## 1. Polarity blindness (physics/decomposition.py, radiometry.py)

McCauley et al. (1986) RR-1/RR-2 (docs/literature_review.md): buried
paleochannels appear BOTH as dark unconsolidated fill (RR-1) AND bright
calcrete/calcite-cemented gravel (RR-2). The round-6/7 contrast was
one-sided dark-only (L-only surrogate `median − L_HH_dB`; co-pol delta with
a dark-side S indicator), which INVERTED bright RR-2 reaches to −2 dB and
scored them 0.

Fixes:
- Span-based two-sided differential (subsurface_decomposition +
  two_sided_delta_sigma_sub_db):
    delta_sigma_sub = 10log10(Span_L) − 10log10(Span_S)
    Span_L = HHHH + 2·HVHV (DHDH; + VVVV when quad/pol)
    Span_S = RHRH + RVRV (CRNA compact covariance trace; reader maps
             RHRH→HH, RVRV→VV; co-pol-only fallback recorded when RVRV
             unavailable)
  Hunt BOTH |delta| > +3.5 dB (RR-2, buried calcrete/gravel under smooth
  sand) AND < −3.5 dB (RR-1, smooth buried alluvial fill under rough
  surface). Modern irrigated IGNP blocks/canals are bright in BOTH bands →
  delta ≈ 0 → separated from genuine buried reaches by construction.
- L-only fallback: two_sided_local_contrast_db =
  |L_HH_dB − local_median(2.5 km block-median field, bilinear upsample)|
  — both RR-1 dark and RR-2 bright score positively.
- Two-sided composite score: Z(|delta|) · I(|delta| > 3.5 dB) ·
  (1 + Z(D_vol)).
- Depth inversion now uses |delta|; the Span-based estimate carries a
  documented positive bias when D_vol rises (rough beds, lit-review
  physics: HV contrast > HH), verified in the synthetic campaign
  (injected 1.8 m truth → 2.0–2.4 m Span estimate; test updated with the
  bias documented, not hidden).
- Plates: D_vol panel rescaled to robust p2–p98 (the hard 0.35 clip
  saturated panel (b) solid yellow).

Tests: tests/test_polarity_two_sided.py (9 tests: Span proxies, both-sign
hunting, both-polarity contrast, masked local median, masked z-scores,
mask erosion, range-ramp detrend).

## 2. Swath-edge & range-ramp corruption (radiometry, orchestrator, miner)

- Thar 164_D_075: the diagonal no-data swath boundary was polluting MAD
  z-scores and stealing the 99.5th percentile Frangi threshold. Fix:
  erode_valid_mask (500 m / 25 px disk erosion) + robust_zscore(x,
  mask=...) computes median/MAD strictly inside the valid mask + Frangi
  percentile threshold inside valid_mask (run_detection valid_mask
  parameter; regression test proves the garbage-steals-threshold failure
  mode and its fix).
- Kutch 041_A_014: SE moisture/incidence gradient. Fix:
  range_ramp_detrend (degree-1 2-D polynomial surface, masked least
  squares) applied before the contrast + Frangi; wired per-target via
  configs/targets.yaml `detrend_range_ramp: true`.

## 3. Same-pass S-band fusion (tools/ls_delta_sigma.py --pair 033|034)

S2 033_164_D_075 CRNA (2026-10-23T14:05:20, Bhoonidhi) co-registered onto
L2 033_164_D_075 DHDH (14:05:21, ASF bearer byte-range) — same NISAR pass
1 s apart — and S2 034 CRNA (2026-11-04T14:05:21) onto L2 034 QPDH
(14:05:21, same second). CRNA subtiles now ALSO save the RVRV covariance
term (tools/bhoonidhi_sband_round.py) so Span_S is the true compact
trace. Gate 2.5 runs LIVE in the fusion with the round-7 real GLO-30
orientation field (crest mode 20.25° NNE-SSW, 3.8 km wavelength) + crest
skeleton lines. IGNP irrigation separates from buried reaches by the
delta ≈ 0 construction (item 1).

## 4. Dune-gap bridging + Gate 2.5 (topology_miner.py)

- _bridge_collinear_components: skeleton components whose nearest
  endpoints are ≤ 250 m apart with the bridge vector aligned within 20°
  of BOTH endpoints' outward chain bearings (BFS-farthest endpoint
  bearing, robust to spurs) are linked — bridge pixels drawn into mask +
  skeleton, relabelled — BEFORE the 1.5 km spur prune and the 2.0 km
  candidate length filter. A ~50 km sinuous channel segmented by
  transverse-dune crossings is no longer discarded as sub-2-km fragments.
- Gate 2.5 (dune-crest azimuth alignment) was implemented in round 7
  (21 tests) and is wired live via the GLO-30 field (CLI --glo30-field /
  workflow input glo30_field, default true).

Tests: tests/test_bridging_and_masked_percentile.py (5 tests: collinear
gap bridged into one ≥2 km candidate; bearing-mismatch NOT bridged;
>250 m gap NOT bridged; helper merge + bridge pixels; masked threshold
regression).

## 5. Sahara positive control (configs/targets.yaml)

ladakh_shyok_fan REPLACED (it imaged the ACTIVE Shyok-Nubra river
confluence — not a buried channel) by sahara_selima_wadihowar: the Wadi
Howar "radar river" across the eastern Sahara / Selima Sand Sheet (bbox
29.0–32.0E, 15.6–17.2N; subwindow 30.5E, 16.4N) — the SIR-A/SIR-C/
PALSAR-documented buried paleodrainage (McCauley et al. 1986; Schaber et
al. 1986; Pachur & Kroepelin 1987; radar imaging depth ≤ 1.5 m hyperarid).
Anonymous CMR probe (2026-11-30): **46 NISAR_L2_GCOV_V1 granules over the
bbox** — real coverage exists for the end-to-end positive-control
recovery. The first live Sahara scan was dispatched (Actions).

## Suite

120/120 green (106 round-7 + 9 polarity + 5 bridging/masked threshold),
both `pytest` and `python -m pytest`, CI matrix 3.11 + 3.12.
