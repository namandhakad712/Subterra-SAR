# SubTerra-SAR `v3.0.0` Release Notes (`SubTerra-SAR-Bench`)

**Release Date:** 2026-12-21 · **EarthArXiv Preprint DOI:** [`10.31223/X5KV6K`](https://doi.org/10.31223/X5KV6K) (Version 2) · **Tag:** `v3.0.0`

## Highlights

1. **22 Verified Optically Invisible Buried Paleochannels (`73.814 km`, `0.00%` OSM Overlap):**
   - Expands the `v2.0.0` Round 18 core (`9` reaches, `28.634 km`) with **13 newly verified reaches (`45.180 km`)** across Rounds 19–20b: **5** Northern Selima (`S5`) `5 MHz Mode 0005 NASV` reaches (`21.671 km`, including the `12.880 km` `C410+C369` trunk), **2** Oman `A3E` reaches (`7.074 km`: `A3E-C1275` + uniform triplicate-MC10k `A3E-C2243`), and **6** Oman `A3NE` reaches (`16.435 km`).
   - Cumulative thin-sand audit spans **19 unique windows (`46,278.52 km²` total; `41,361.96 km²` bare sand)** with **79/79** six-panel Gate 4 visual reviews (`0` abstentions) and `depth_estimate_m = null` (`R17M2`).
2. **11-Year Multi-Mission Cross-Sensor Confirmation (`22/22`) & Novelty Audit:**
   - Every reach is confirmed pixel-for-pixel against independent 2015–2021 JAXA ALOS-2 PALSAR-2 F02DAR mosaics (`r_all = 0.9324–0.9808`, median `0.9610`; zero-clamp-excluded `r_nz = 0.9401–0.9821`, median `0.9646`; `r_nz > r_all` on `22/22`).
   - Conservative literature & GLO-30 D8 novelty auditing classifies **16** Oman Dhofar–Nejd reaches (`48.879 km` across `7` tiles = `17,133.54 km²`) as newly mapped extensions and **6** Eastern Saharan Selima reaches (`24.935 km`) as independent multi-mission confirmations of known systems.
3. **Official NISAR HDF5 NESZ Scaling Breakthrough (`R20M1`):**
   - Proves why `20 MHz Mode 2005 DHDH` (`NESZ = -21.858 dB`, `SNR = +1.05 dB`, `0` verified) clips ultra-dark radar rivers over Northern Selima (`S5`) while `5 MHz Mode 0005 NASV` (`NESZ = -30.559 / -33.732 dB`, `SNR = +3.91 / +6.22 dB`) obeys the `-6.02 dB` bandwidth scaling law, restores radiometric fidelity (`Deming 0.769`, `r = 0.9437`), and unlocks `21.671 km` of buried paleochannels—replicated in Kufrah (`K1`, `r = 0.9242`, honest `0/13` false positives).
4. **Multi-Epoch Post-Cyclone Sand-Mantle Attenuation Discovery (`R20M2`):**
   - Eight-epoch tracking (`2015–2026`, `120 VALID`, `16` Oman 2016 `JAXA_MOSAIC_GAP`) explains post-2018 contrast compression via `-2.79 to -3.84 dB` HH / `-2.86 to -3.72 dB` HV vadose-moisture attenuation on Oman interfluves while channel cores stay within `0.59 dB`, `linci` drifts `0.0°`, Selima stays invariant (`< 0.36 dB`), and 2026 NISAR confirms dry recovery (`-16.56 dB`), explicitly flagging `2020-01-15` as pre-ARB01.
5. **Upgraded EarthArXiv Version 2 Preprint, 164-Proof WebP Portal & Reproducibility:**
   - Rebuilt `paper/main.pdf` (14 pages, EarthArXiv cover sheet with DOI `10.31223/X5KV6K`, sole author Naman Dhakad, 24 verified references).
   - Upgraded GitHub Pages portal (`site/index.html`, 11-tab Evidence Explorer) and gallery (`site/gallery.html`, **164** WebP proofs compressed `52.4×` from `447.7 MB` PNGs to `8.54 MB` thumbnails).
   - Full offline regression suite: **360 passed, 4 local-OSM skipped (`0` failed)**; Generation-6 failure memory (`R20M1`, `R20M2`); archival `release/v1.0.0/` and `release/v2.0.0/` preserved untouched.
