# Live pass 1 note (honest iteration record)

- Pass 1 (2026-11-29, run on NISAR_L2_PR_GCOV_034_063_D_075_4005_DHDH_A
  2026-10-28 + 036_063_D_075_4005 2026-11-21, 2500x2500 @ 20 m, valid 1.0):
  256 raw Frangi components, ALL falsified at the pre-filter
  (largest 0.977 km < 2.0 km min length; 255 spurs < 1.5 km).
- Root cause (methodological, literature-motivated): frangi_sigmas [1,2,4,8]
  scanned channel widths 20-160 m at 20 m pixels, while the target hypothesis
  (Ghaggar-Hakra/Sarasvati tributary paleochannels beneath the Thar dune
  corridor) implies 200-500 m wide channels (docs/literature_review.md rows
  on paleochannel morphology), i.e. 10-25 px at 20 m.
- Action: extend frangi_sigmas to [1,2,4,8,16] (20-320 m) in
  configs/targets.yaml BEFORE claiming a no-detection result at target
  scales. Pass 2 runs on the same ingest cache; both passes recorded.
