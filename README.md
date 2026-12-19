# SubTerra-SAR (`v1.0.0` · `SubTerra-SAR-Bench`)

[![Release](https://img.shields.io/badge/release-v1.0.0-0f766e.svg)](release/v1.0.0/RELEASE_NOTES_v1.0.0.md)
[![Live Monograph & Gallery](https://img.shields.io/badge/GitHub%20Pages-Monograph%20%26%2075--Proof%20Gallery-b45309.svg)](https://namandhakad712.github.io/Subterra-SAR/)
[![Pytest Suite](https://img.shields.io/badge/pytest-310%20passed%20%7C%204%20skipped-16a34a.svg)](outputs/pytest_report.txt)
[![Verified Catalog](https://img.shields.io/badge/live%20catalog-6%20Round--9%20features%20(depth%3Dnull)-2563eb.svg)](catalog/verified_anomalies.geojson)
[![Visual Proof Archive](https://img.shields.io/badge/visual%20proofs-75%20PNG%20plates%20%26%20chips-7c3aed.svg)](https://namandhakad712.github.io/Subterra-SAR/gallery.html)
[![Code License](https://img.shields.io/badge/code-MIT-475569.svg)](LICENSE)
[![Dataset License](https://img.shields.io/badge/dataset-CC--BY--4.0-475569.svg)](release/v1.0.0/DATASET_CARD.md)

**Dual-frequency (L-band 24 cm + S-band 9.4 cm) and full quad-polarimetric (`QPDH`) NISAR subsurface paleochannel discovery, five-gate adversarial physical falsification, modality-firewall auditing, and cryptographically provenanced Earth-science benchmarking.**

> **Frozen `v1.0.0` Scientific Verdict (2026-12-19 · Round 17 Checkpoint):**
> Across live authenticated NASA Earthdata (`NISAR_L2_GCOV_V1`) and ISRO Bhoonidhi (`NISAR_SSAR_GCOV`) campaigns (Rounds 6–17), SubTerra-SAR recovers **4/4** documented radar-river segments of the lower **Wadi Howar** positive control in the Eastern Sahara (`L = 2.67–6.80 km`, `SI = 1.17–1.66`, `p = 9.99e-4`) and **2** L-only surface geomorphic detections on the northern Great Rann of Kutch margin (`C049`, `C596`; live same-date `|L − S| ≈ 1.0 dB`). Full five-gate physical auditing of all **18 Round-14 Thar S-band ML reaches (`R01`–`R18`)** falsified **18/18 (`0/18` survivors)**, independently confirmed by live same-second dual-band `L − S` and `QPDH` measurements on `R01`–`R09` (**0/9** inside `[3.5, 9.5] dB`; `|L − S| = 1.010–2.223 dB`; Cloude–Pottier dihedral double-bounce `α = 74.79°–81.36°` on `R06/R07/R09`). A pure-physics, **zero-ML**, **zero-DEM-input (`R15M3`)** dual-band `L − S` + `QPDH` scan across **1,728 km²** of the hyper-arid Western Thar Sand Sea (**349.20 km²** unmasked `NDVI_max_3yr <= 0.14` outside 150 m live OSM) yielded an **honest zero** (**0** narrow-scale, **0/18** broad-scale, **0/8** Gate 4 visual survivors; max `|L − S| >= 3.5 dB` connected-component span **0.12–0.45 km** vs. `2.0 km` continuity gate), physically consistent with active 10–30 m mega-draa sand cover exceeding L-band two-way imaging depth (~0.8–1.6 m). The verified live catalog (`catalog/verified_anomalies.geojson`) remains untouched at **6 Round-9 features** (all `depth_estimate_m: null`).

### Navigation & Key Deliverables
- **Interactive Monograph Portal:** [GitHub Pages Monograph (`site/index.html`)](https://namandhakad712.github.io/Subterra-SAR/)
- **75-Proof Optimized Visual Gallery (WebP + 4× Zoom Lightbox):** [Visual Proof Gallery (`site/gallery.html`)](https://namandhakad712.github.io/Subterra-SAR/gallery.html)
- **Publication-Ready 8-Page Preprint:** [`paper/main.pdf`](paper/main.pdf) · [`paper/main.tex`](paper/main.tex) · [`paper/references.bib`](paper/references.bib)
- **Cryptographic Provenance & Benchmark Card:** [`catalog/AUDIT_CERTIFICATE.md`](catalog/AUDIT_CERTIFICATE.md) · [`release/v1.0.0/DATASET_CARD.md`](release/v1.0.0/DATASET_CARD.md) · [`release/v1.0.0/dataset_meta.yaml`](release/v1.0.0/dataset_meta.yaml)
- **Next-Campaign Bootstrap & Citation:** [`HANDOFF_ROUND18_NEW_SESSION.md`](HANDOFF_ROUND18_NEW_SESSION.md) · [`CITATION.cff`](CITATION.cff)

---

## 1. Quantitative Empirical Summary (`v1.0.0`)

| Benchmark / Audit Partition | Study Region & Scope | Ground-Truth Quantitative Metrics | Epistemic Verdict |
| :--- | :--- | :--- | :--- |
| **Eastern Sahara Positive Control** (`sahara_selima_wadihowar`) | Lower Wadi Howar documented radar river | **4/4** segments (`C1220`, `C1430`, `C1808`, `C2325`); `L = 2.67–6.80 km`, `SI = 1.17–1.66`, `p = 9.99e-4` | **PASS** (0 Bhoonidhi S-band → `depth_estimate_m: null`) |
| **Great Rann of Kutch Margin** (`kutch_northern_margin`) | Allah Bund northern flank | **2** L-only features (`C049`: `2.502 km`, `C596`: `2.702 km`); live same-date `|L − S| = 1.054 / 1.028 dB` (`3.6–4.8%` in band) | **L-Only Surface Geomorphic** (`depth_estimate_m: null`) |
| **Alpine Negative Control** (`ladakh_shyok_fan`) | Exposed high-relief Shyok alluvial fan | **0** false-positive catalog promotions under live L-band gating | **PASS** (0 FP) |
| **Multi-Archive Dual-Band Census (`R17M2`)** | Western Thar, Rub' al Khali, Wadi Howar | Western Thar: **26 L (`6 QPDH`) / 219 S**; Rub' al Khali: **183 L / 0 S**; Wadi Howar: **66 L / 0 S** (`HTTP 404`) | Simultaneous `L − S` currently India/Thar only |
| **Thar `R01`–`R18` Five-Gate Audit (Rounds 14–17)** | 5 Thar corridors (`23.42 km` local / `23.55 km` cloud) | Funnel: `18 → 12 OSM → 10 GLO-30 → 4 1km-GST → 0 S2-3yr-NDVI → 0 Gate-4`; live `R01`–`R09`: **0/9** in `[3.5, 9.5] dB`, `QPDH α = 74.79°–81.36°` (`R06/R07/R09`) | **0 / 18 Falsified** (100% surface confounders) |
| **Western Thar Pure-Physics Dual-Band Scan (`WT1`–`WT3`)** | `1,728 km²` total (`349.20 km²` unmasked dry sand `NDVI_max_3yr <= 0.14`) | Zero ML, zero DEM input (`R15M3`); **0** narrow-scale, **0/18** broad-scale, **0/8** Gate 4 visual; max `|Δσ_sub| >= 3.5 dB` span **0.12–0.45 km** | **Honest Zero** (10–30 m active dunes > L-band imaging depth) |

![Round 17 Dual-Band L-S and Full Quad-Pol Western Thar Audit Plate](outputs/figures/round17_fig1_western_thar_dualband_ls_qpdh_plate.png)

---

## 2. Electromagnetic Formulation & Institutional Failure-Memory Guardrails

SubTerra-SAR enforces four binding methodological invariants extracted from empirical failure audits across Rounds 10–17 (`state/memory/`):

| Physical Law / Guardrail | Mathematical Formulation & Thresholds | Scientific Rationale |
| :--- | :--- | :--- |
| **Dry-Sand Dielectric Skin Depth** (`ε' = 2.55, ε'' = 0.012`) | $\delta_p = \lambda_0 / (2\pi \varepsilon'')$: **L-band (24 cm)** $\delta_p = 3.18\text{ m}$ (two-way imaging $\approx 0.8\text{–}1.6\text{ m}$); **S-band (9.4 cm)** $\delta_p = 1.24\text{ m}$ ($\approx 0.3\text{–}0.6\text{ m}$) | Explains why S-band alone cannot image deep Thar paleochannels and why active 10–30 m Western Thar mega-draa exceed L-band penetration. |
| **Dry-Sand-Centered Span Differential (`R17M1`)** | $\Delta\sigma_{\text{sub}} = 10\log_{10}(\text{Span}_L) - 10\log_{10}(\text{Span}_S) - b_{\text{dry}}$; band-pass $3.5 \le |\Delta\sigma_{\text{sub}}| \le 9.5\text{ dB}$, $L_{\text{HH}} \le -8.0\text{ dB}$ | Centering $b_{\text{dry}}$ strictly on unmasked hyper-arid dry sand eliminates inter-band bias from irrigated cropland and dune slopes. |
| **Full `3×3` Pauli `[T₃]` Cloude–Pottier `H / α`** | $H = -\sum_{i=1}^3 p_i \log_3 p_i$, $\bar{\alpha} = \sum_{i=1}^3 p_i \alpha_i$ (surface $\alpha < 42^\circ$, volume $42^\circ\text{–}55^\circ$, dihedral $\alpha > 60^\circ$) | Distinguishes buried rough-bed Bragg scattering from anthropogenic dihedral double-bounce (`R06/R07/R09` exposed at `74.79°–81.36°`). |
| **Modality Firewall (`R15M3`)** | $\text{Inputs}(\text{detector}) \cap \{\text{DEM}, \text{slope}, \text{TPI}\} = \emptyset$ | Prevents circular evaluation leakage into Gate 2 Copernicus GLO-30 scoring (retired Gen-2 run `7260013705553772545` at 857 candidates). |
| **Multi-Season Optical Pre-Masking (`R16M1`)** | Sentinel-2 L2A PB05 (`−0.1` BOA offset) 3-year max $\text{NDVI}_{2024\text{–}2026} \le 0.14$ (strict) / $< 0.18$ + 150 m live Overpass OSM | Single dry-season acquisitions miss winter-irrigated Thar parcels; 3-year max NDVI eliminates 100% of seasonal cropland confounders prior to radar inference. |
| **Multi-Archive Coverage Discipline (`R17M2`)** | Live CMR + Bhoonidhi census required before assuming dual-band `L − S` availability | Confirms 0 online Bhoonidhi S-band granules over Sahara and Arabia (`HTTP 404`), preserving `depth_estimate_m: null` where `L − S` is unobserved. |

---

## 3. Five-Gate Physical Falsification Funnel (`R01`–`R18`, Rounds 14–17)

Round 14 evolutionary optimization (Candidate 463 across 986 search candidates) lifted the single-band S-band discovery score by `+49.8%` (`0.4153 → 0.6223`) and extracted 18 unseen-T2 Thar reaches (`23.42 km` local / `23.55 km` cloud). Independent five-gate physical auditing in Rounds 16–17 falsified every single reach:

| Falsification Stage | Surviving Reaches | Quantitative Empirical Findings |
| :--- | :---: | :--- |
| **0. Round 14 S-Band Unseen-T2 (Cand. 463)** | **18 / 18** | `23.42 km` local / `23.55 km` cloud across 5 Thar corridors (`catalog/round16_r01_r18_full_audit.csv`) |
| **+ Gate 1: Live Overpass OSM** (`100 m`, `< 15%`) | **12 / 18** | Rejects `R01, R02, R05, R07, R09` (`power=line` at `0–6.1 m`) and `R08` (`railway=rail`, `36.7 m`) |
| **+ Gate 2: Copernicus GLO-30 Strict** (`slope <= 3.5°`, `TPI <= +2.0 m`) | **10 / 18** | Rejects topographic highs `R14` (`TPI = +3.08 m` sand mound) and `R06` (`+2.34 m`) |
| **+ Gate 2.5: 1 km Flanking GST & Interdune Periodicity** | **4 / 18** | Flags 4/4 deep Pugal interdune playas (`R10`–`R13`, `TPI = −4.29 to −5.14 m`) plus `R01, R15, R17` |
| **+ Gate 3: Sentinel-2 3-Yr Max NDVI** (2024–2026, `< 0.18`) | **0 / 18** | 100% of reaches green seasonally (`NDVI_max_3yr = 0.186–0.768`) — zero hyper-arid sand |
| **+ Gate 4: 18/18 Six-Panel Visual Audit** (10 m Dry RGB) | **0 / 18** | 8 farm parcels, 4 exposed white gypsum playas, 4 village/expressway margins (`R16`), 1 dune mound, 1 exposed piedmont wash (`R03`) |
| **+ Round 17 Live Same-Second `L − S` + `QPDH`** (`R01`–`R09`) | **0 / 9** | `|L − S| = 1.010–2.223 dB` (`0.0–2.5%` in `[3.5, 9.5] dB`); dihedral double-bounce `α = 74.79°–81.36°` on `R06/R07/R09` |

![Round 16 Five-Gate Physical Falsification Summary Plate](outputs/figures/round16_fig1_r01_r18_physical_falsification_plate.png)

---

## 4. Complete Archived Proof & Visual Evidence Inventory (75 Unique Proofs)

Every machine-readable audit ledger, cryptographic SHA-256 manifest, Gate 4 visual review log, and high-resolution 300-DPI plate/chip is committed in this repository and rendered in the **[75-Proof WebP Visual Gallery](https://namandhakad712.github.io/Subterra-SAR/gallery.html)** (`275.1 MB` archival PNGs compressed **79.4×** to `3.47 MB` WebP thumbnails + `19.67 MB` high-resolution `1800 px` lightbox assets):

| Proof Archive Partition | Count | Tracked Repository Path | Verification Status |
| :--- | :---: | :--- | :--- |
| **Hero Publication Plates (Rounds 15–17)** | `4` PNG (+ `4` SVG) | `outputs/figures/round{15,16,17}_fig*.png` | SHA-256 hashed in `release/v1.0.0/dataset_meta.yaml` |
| **Live Positive & Negative Control Plates + Funnels** | `8` PNG | `outputs/figures/{sahara,kutch,ladakh}_*live*.png` | Grounds `catalog/verified_anomalies.geojson` (6 features) |
| **Round 17 Western Thar Gate 4 Six-Panel Chips** | `8` PNG | `outputs/chips/round17_western_thar/*.png` | Zero-abstention audited (`state/round17_gate4_visual_review.jsonl`) |
| **Round 16 Thar `R01`–`R18` Gate 4 Six-Panel Chips** | `18` PNG | `outputs/chips/round16_r01_r18/*.png` | Zero-abstention audited (`state/gate4_visual_review.jsonl`) |
| **Round 10–11 Live Dual-Band Sweeps & 6-Panel Chips** | `19` PNG | `outputs/figures/{sweep_round11,thar_course}_*.png` & `outputs/chips/round10_034/*.png` | Same-pass L−S & GLO-30 dune orientation archive |
| **Round 14 S-Band ML Archive (Falsified in R16–17)** | `8` PNG | `outputs/figures/round14_fig{1..8}_*.png` | Transparently retained & badged superseded/falsified |
| **Synthetic Calibration & Baseline Live Scans** | `10` PNG | `outputs/figures/*_plate_300dpi.png` & `*_gate_funnel.png` | Frozen seed `42` pre-live calibration benchmarks |
| **Structured Audit Ledgers & Manifests** | `10+` CSV/JSON/GeoJSON | `catalog/*.{csv,geojson,md}`, `state/*.{json,jsonl}`, `outputs/pytest_report.txt` | **310 passed, 4 skipped** (`0` failed) CI verified |

---

## 5. Installation, Verification & Authenticated Reproduction

```bash
pip install -e ".[dev,geo,earthdata]"
python3 -m pytest -v                        # 310 passed, 4 skipped (outputs/pytest_report.txt)
subterra-sar scan --target thar_jaisalmer_core --mode live
subterra-sar scan --target kutch_northern_margin --mode live
```

### Live Satellite Archive Credentials (Zero Secrets Committed)
- **NASA Earthdata (`NISAR_L2_GCOV_V1` L-Band):** Generate an EDL Bearer JWT at `https://urs.earthdata.nasa.gov` and export `SUBTERRA_EDL_TOKEN` (or `EARTHDATA_TOKEN`). Byte-range HDF5 streaming resolves CloudFront presigned URLs (`HTTP 303`) directly without downloading full multi-gigabyte granules.
- **ISRO Bhoonidhi (`NISAR_SSAR_GCOV` S-Band):** Register at `https://bhoonidhi.nrsc.gov.in` and export `BHOO_USERNAME` and `BHOO_PASSWORD`. The client (`src/subterra_sar/ingest/bhoonidhi.py`) enforces API rate limits and never writes credentials to disk or logs.

---

## 6. Repository Architecture (`v1.0.0`)

| Path | Role |
| :--- | :--- |
| `paper/main.pdf` · `paper/main.tex` · `paper/references.bib` | Publication-grade 8-page preprint (3 figures, 4 tables, 12 verified CrossRef references) |
| `site/index.html` · `site/gallery.html` · `site/assets/` | GSAP-animated GitHub Pages monograph portal + 75-proof WebP visual gallery (`4×` zoom/pan Lightbox) |
| `release/v1.0.0/` | `SubTerra-SAR-Bench v1.0.0` metadata (`dataset_meta.yaml` with 18 SHA-256 checksums, `DATASET_CARD.md`, `RELEASE_NOTES_v1.0.0.md`) |
| `CITATION.cff` | Machine-readable Citation File Format (`CFF 1.2.0`) parsed natively by GitHub |
| `HANDOFF_ROUND18_NEW_SESSION.md` | Clean Round 18 session bootstrap for thin-sand (`< 2 m`) Sahara/Arabia `QPDH` + InSAR coherence |
| `catalog/verified_anomalies.geojson` | Frozen Round-9 verified live catalog (**6 features**, all `depth_estimate_m: null`) |
| `catalog/round16_r01_r18_full_audit.csv` | Five-gate falsification ledger for `R01`–`R18` (`0/18` survivors) |
| `catalog/round17_r01_r09_live_dualband_audit.csv` | Live same-second `L − S` & `QPDH` audit of `R01`–`R09` (`0/9` in `[3.5, 9.5] dB`) |
| `catalog/round17_western_thar_dualband_candidates.csv` | Western Thar `WT1` broad-scale pure-physics candidates (`0/18` survivors) |
| `catalog/AUDIT_CERTIFICATE.md` & `catalog/AGENT_MEMORY.md` | Reconciled cryptographic provenance certificate (`310 passed / 310 collected`) & cross-round memory |
| `outputs/figures/` & `outputs/chips/` | All 75 archival 300-DPI PNG plates & six-panel Gate 4 verification chips |
| `src/subterra_sar/` & `tests/` | Dual-band SAR physics, Cloude–Pottier `QPDH`, five-gate falsifiers, and **310 passing** offline regression tests |

---

## 7. How to Cite SubTerra-SAR (`v1.0.0`)

GitHub parses [`CITATION.cff`](CITATION.cff) directly via the **"Cite this repository"** button. For manuscripts, theses, or benchmark evaluations, use the BibTeX, APA, or IEEE entries below:

### BibTeX (Software & `SubTerra-SAR-Bench v1.0.0` Dataset)
```bibtex
@software{subterra_sar_2026_v1,
  author       = {Dhakad, Naman and {SubTerra-SAR Research Collective}},
  title        = {{SubTerra-SAR (v1.0.0 / SubTerra-SAR-Bench): Dual-Frequency L/S-Band and Quad-Pol NISAR Subsurface Paleochannel Discovery and Adversarial Falsification Benchmark}},
  version      = {1.0.0},
  year         = {2026},
  month        = dec,
  publisher    = {GitHub},
  url          = {https://github.com/namandhakad712/Subterra-SAR},
  note         = {Release tag v1.0.0; CC-BY-4.0 dataset / MIT code; 310 passed, 4 skipped offline verification suite}
}
```

### BibTeX (Technical Preprint)
```bibtex
@misc{subterra_sar_2026_preprint,
  author       = {Dhakad, Naman and {SubTerra-SAR Research Collective}},
  title        = {Physics-First Adversarial Falsification in Dual-Frequency (L/S-Band) and Quad-Polarimetric NISAR Subsurface Paleochannel Discovery},
  year         = {2026},
  howpublished = {SubTerra-SAR v1.0.0 Technical Preprint (paper/main.pdf)},
  url          = {https://github.com/namandhakad712/Subterra-SAR/blob/main/paper/main.pdf}
}
```

### APA / Nature Style
> Dhakad, N., & SubTerra-SAR Research Collective. (2026). *SubTerra-SAR (Version 1.0.0 / SubTerra-SAR-Bench): Dual-Frequency L/S-Band and Quad-Pol NISAR Subsurface Paleochannel Discovery and Adversarial Falsification Benchmark* [Computer software & dataset]. GitHub. https://github.com/namandhakad712/Subterra-SAR

### IEEE Style
> N. Dhakad and SubTerra-SAR Research Collective, "SubTerra-SAR (v1.0.0 / SubTerra-SAR-Bench): Dual-Frequency L/S-Band and Quad-Pol NISAR Subsurface Paleochannel Discovery and Adversarial Falsification Benchmark," GitHub Repository, Release v1.0.0, Dec. 2026. [Online]. Available: https://github.com/namandhakad712/Subterra-SAR

---

## 8. Foundational Literature References

All foundational radar-penetration, polarimetric decomposition, and paleohydrology citations below match `paper/references.bib` verbatim:

1. **McCauley, J. F. et al.** (1982). Subsurface valleys and geoarcheology of the eastern Sahara revealed by shuttle radar. *Science*, 218(4576), 1004–1020. `doi:10.1126/science.218.4576.1004`
2. **Elachi, C., Roth, L. E., & Schaber, G. G.** (1984). Spaceborne radar subsurface imaging in hyperarid regions. *IEEE Transactions on Geoscience and Remote Sensing*, GE-22(4), 383–388. `doi:10.1109/TGRS.1984.350641`
3. **Schaber, G. G. et al.** (1986). Shuttle imaging radar: physical controls on signal penetration and subsurface scattering in the eastern Sahara. *IEEE Transactions on Geoscience and Remote Sensing*, GE-24(4), 603–623. `doi:10.1109/TGRS.1986.289677`
4. **McCauley, J. F. et al.** (1986). Paleodrainages of the Eastern Sahara — the radar rivers revisited (SIR-A/B implications for a mid-Tertiary trans-African drainage system). *IEEE Transactions on Geoscience and Remote Sensing*, GE-24(4), 624–648. `doi:10.1109/TGRS.1986.289678`
5. **Cloude, S. R., & Pottier, E.** (1997). An entropy based classification scheme for land applications of polarimetric SAR. *IEEE Transactions on Geoscience and Remote Sensing*, 35(1), 68–78. `doi:10.1109/36.551935`
6. **Paillou, P.** (2017). Mapping palaeohydrography in deserts: contribution from space-borne imaging radar. *Water*, 9(3), 194. `doi:10.3390/w9030194`
7. **Ghose, B., Kar, A., & Husain, Z.** (1979). The lost courses of the Saraswati River in the Great Indian Desert: new evidence from Landsat imagery. *The Geographical Journal*, 145(3), 446–452. `doi:10.2307/633213`
8. **Giosan, L. et al.** (2012). Fluvial landscapes of the Harappan civilization. *Proceedings of the National Academy of Sciences*, 109(26), E1688–E1694. `doi:10.1073/pnas.1112743109`
9. **Maurya, D. M. et al.** (2008). Late Quaternary geomorphic evolution of the coastal zone of Kachchh, western India. *Journal of Coastal Research*, 24(3), 746–758. `doi:10.2112/05-0500.1`
10. **Lancaster, N., Gaddis, L., & Greeley, R.** (1992). New airborne imaging radar observations of sand dunes: Kelso Dunes, California. *Remote Sensing of Environment*, 39(3), 233–238. `doi:10.1016/0034-4257(92)90088-2`
11. **Dabbagh, A. E., Al-Hinai, K. G., & Khan, M. A.** (1997). Detection of sand-covered geologic features in the Arabian Peninsula using SIR-C/X-SAR data. *Remote Sensing of Environment*, 59(2), 375–382. `doi:10.1016/S0034-4257(96)00160-5`
12. **Biswas, R. et al.** (2025). Reconstruction of the lost Saraswati river course and its associated palaeochannels using multi-resolution SAR and MSS images in the northwestern desertic plains of Rajasthan, India. *Remote Sensing Applications: Society and Environment*, 38, 101559. `doi:10.1016/j.rsase.2025.101559`

---

## 9. Dual Licensing

- **Source Code (`src/`, `tests/`, `site/`):** [MIT License](LICENSE).
- **Benchmark Catalogs, Audit Tables, Visual Plates, Chips & Technical Preprint (`catalog/`, `outputs/`, `release/v1.0.0/`, `paper/`):** CC-BY-4.0.
