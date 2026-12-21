# SubTerra-SAR (`v2.0.0` · `SubTerra-SAR-Bench`)

[![Release](https://img.shields.io/badge/release-v2.0.0-0f766e.svg)](release/v2.0.0/RELEASE_NOTES_v2.0.0.md)
[![Live Monograph & Gallery](https://img.shields.io/badge/GitHub%20Pages-Monograph%20%26%20112--Proof%20Gallery-b45309.svg)](https://namandhakad712.github.io/Subterra-SAR/)
[![Pytest Suite](https://img.shields.io/badge/pytest-326%20passed%20%7C%204%20skipped-16a34a.svg)](outputs/pytest_report.txt)
[![Round 18 Verified Buried](https://img.shields.io/badge/Round%2018%20buried-9%20reaches%20(28.634%20km%2C%200%25%20OSM)-0f766e.svg)](catalog/round18_verified_paleochannels.geojson)
[![Visual Proof Archive](https://img.shields.io/badge/visual%20proofs-112%20PNG%20plates%20%26%20chips-7c3aed.svg)](https://namandhakad712.github.io/Subterra-SAR/gallery.html)
[![Code License](https://img.shields.io/badge/code-MIT-475569.svg)](LICENSE)
[![Dataset License](https://img.shields.io/badge/dataset-CC--BY--4.0-475569.svg)](release/v2.0.0/DATASET_CARD.md)

**Pure-physics multi-orbit L-band (`24 cm`) and dual-frequency (`L/S-band` + quad-pol `QPDH`) NISAR subsurface paleochannel discovery, five-gate adversarial physical falsification, modality-firewall auditing, and cryptographically provenanced Earth-science benchmarking.**

> **Release `v2.0.0` Scientific Verdict (2026-12-21 · Round 18 Thin-Sand Discovery + Full Falsification Lineage):**
> Across **9 hyper-arid thin-sand windows totaling 22,028.32 km²** (**21,065.93 km²** bare sand = **95.63%**, `NDVI_max_3yr <= 0.145`; **17,628.53 km²** valid dual-orbit multiscale domain) in the **Eastern Sahara** and **Rub' al Khali margins**, live authenticated NASA NISAR L-band streaming (**36 `NISAR_L2_GCOV_V1`** + **18 `NISAR_L2_GUNW_V1`** granules) coupled with a strictly **zero-ML, zero-DEM-input (`R15M3`)** multi-scale cross-orbit detector (`src/subterra_sar/discovery/multiscale_lband.py`) verified **9 authentic, optically invisible buried paleochannels (`28.634 km` total length)**: **1** cutting orthogonally beneath wind-blown sand streaks in the **Central Selima Sand Sheet** (`S2-C863`, `3.264 km`) and **8** mapping a dendritic sand-filled paleodrainage network beneath the dead-flat **Shisr–Dhofar Nejd Apron, Oman** (`A3`, `25.370 km`). All **9/9** clear programmatic Geofabrik OSM PBF Gate 1 with **`0.00%` overlap** at both `150 m` and `100 m`, **100%** 6-panel Gate 4 visual inspection (`33/33` chips, zero abstentions), `Prom_1km = 2.63–4.51 dB`, `Temp = 1.00`, `MC p = 0.000999`, and **0/0** active-dune false positives (`A1`, `A4`). Simultaneously, Round 18 issued a transparent formal erratum (**`R18M2`**) falsifying the legacy Round-9 lower Wadi Howar control (`C1220/C1430/C1808/C2325`) as modern Nile River/floodplain false positives (`73.10%/69.40%` 150 m OSM overlap, `NDVI = 0.22–0.44`, `Coh = 0.127–0.238`). All earlier `v1.0.0` benchmark baselines—**0/18** Thar `R01`–`R18` S-band ML survivors, **0/9** live `R01`–`R09` `L − S` in-band (`QPDH α = 74.79°–81.36°`), and **349.20 km²** Western Thar `WT1`–`WT3` honest zero (`219` online Bhoonidhi S-band vs. `0` Sahara/Arabia)—remain archived and verified.

### Navigation & Key Deliverables
- **Interactive Monograph Portal:** [GitHub Pages Monograph (`site/index.html`)](https://namandhakad712.github.io/Subterra-SAR/)
- **112-Proof Optimized Visual Gallery (WebP + 4× Zoom Lightbox):** [Visual Proof Gallery (`site/gallery.html`)](https://namandhakad712.github.io/Subterra-SAR/gallery.html)
- **Round 18 Verified Buried Paleochannel Catalog & Verdict:** [`catalog/round18_verified_paleochannels.geojson`](catalog/round18_verified_paleochannels.geojson) · [`docs/ROUND18_SCIENTIFIC_VERDICT.md`](docs/ROUND18_SCIENTIFIC_VERDICT.md)
- **Publication-Ready Preprint:** [`paper/main.pdf`](paper/main.pdf) · [`paper/main.tex`](paper/main.tex) · [`paper/references.bib`](paper/references.bib)
- **Cryptographic Provenance & Benchmark Cards:** [`catalog/AUDIT_CERTIFICATE.md`](catalog/AUDIT_CERTIFICATE.md) · [`release/v2.0.0/DATASET_CARD.md`](release/v2.0.0/DATASET_CARD.md) · [`release/v2.0.0/dataset_meta.yaml`](release/v2.0.0/dataset_meta.yaml) (plus archival [`release/v1.0.0/`](release/v1.0.0/DATASET_CARD.md))
- **Citation & Session Lineage:** [`CITATION.cff`](CITATION.cff) · [`catalog/AGENT_MEMORY.md`](catalog/AGENT_MEMORY.md)

---

## 1. Quantitative Empirical Summary (`v2.0.0` + Archival `v1.0.0`)

| Benchmark / Audit Partition | Study Region & Scope | Ground-Truth Quantitative Metrics | Epistemic Verdict |
| :--- | :--- | :--- | :--- |
| **Round 18 Verified Buried Paleochannels** (`catalog/round18_verified_paleochannels.geojson`) | 9 Eastern Sahara & Rub' al Khali windows (`22,028.32 km²`; `21,065.93 km²` bare sand = `95.63%`) | **9** optically invisible dark buried reaches (**`28.634 km`**): `1` Selima (`3.264 km`) + `8` Shisr–Dhofar (`25.370 km`); `Δσ = −5.06 to −3.43 dB`, `Prom_1km = 2.63–4.51 dB`, `Coh = 0.447–0.598`, `OSM 150m/100m = 0.00%`, `MC p = 0.000999` | **VERIFIED (`9/9`, `depth = null`)** |
| **Round 18 Active-Dune Negative Controls** (`A1`, `A4`) | Wadi Dawasir–Mundafan & Sabkhat Matti (`4,793.78 km²`) | `Coh_12d = 0.102–0.158`, cross-orbit `r = −0.0592 to +0.1155`, `0` candidates extracted | **PASS (`0/0` FP)** |
| **Archival Round-9 Wadi Howar Erratum (`R18M2`)** (`catalog/verified_anomalies.geojson`) | Lower Wadi Howar (`C1220`, `C1430`, `C1808`, `C2325`) | Geofabrik OSM PBF 150 m overlap **`73.10%`** (`0.0 m` Nile River), **`69.40%`** (`0.0 m` farmland), `2.67%`, `11.36%`; `NDVI = 0.22–0.44`, `Coh = 0.127–0.238` | **FALSIFIED ERRATUM (`R18M2`)** |
| **Great Rann of Kutch Margin** (`kutch_northern_margin`) | Allah Bund northern flank (`C049`, `C596`) | `2.502 km` / `2.702 km`; live same-date `|L − S| = 1.054 / 1.028 dB` (`3.6–4.8%` in band) | **L-Only Surface Geomorphic (`depth = null`)** |
| **Multi-Archive Dual-Band Census (`R17M2`)** | Western Thar, Rub' al Khali, Sahara | Western Thar: **26 L (`6 QPDH`) / 219 S**; Rub' al Khali: **183 L / 0 S**; Sahara Wadi Howar: **66 L / 0 S**; Sahara/Arabia CMR `QPDH` = **0**, Kufrah = `145/145 NASV` | Simultaneous `L − S` India/Thar only |
| **Thar `R01`–`R18` Five-Gate Audit (Rounds 14–17)** | 5 Thar corridors (`23.42 km` local / `23.55 km` cloud) | Funnel: `18 → 12 OSM → 10 GLO-30 → 4 1km-GST → 0 S2-3yr-NDVI → 0 Gate-4`; live `R01`–`R09`: **0/9** in `[3.5, 9.5] dB`, `QPDH α = 74.79°–81.36°` (`R06/R07/R09`) | **0 / 18 Falsified** |
| **Western Thar Pure-Physics Dual-Band Scan (`WT1`–`WT3`)** | `1,728 km²` total (`349.20 km²` unmasked dry sand `NDVI_max_3yr <= 0.14`) | Zero ML, zero DEM input (`R15M3`); **0** narrow-scale, **0/18** broad-scale, **0/8** Gate 4 visual; max `|Δσ_sub| >= 3.5 dB` span **0.12–0.45 km** | **Honest Zero** (10–30 m active dunes) |

![Round 18 Verified Thin-Sand Paleochannel Showcase](outputs/figures/round18_fig2_verified_paleochannel_showcase.png)

![Round 18 Three-Axis Desert Falsification Phase Diagram](outputs/figures/round18_fig3_falsification_phase_diagram.png)

---

## 2. Electromagnetic Formulation & Institutional Failure-Memory Guardrails

SubTerra-SAR enforces six binding methodological invariants extracted from empirical failure audits across Rounds 10–18 (`state/memory/3_failure_registry.yaml`, `generation = 5`):

| Physical Law / Guardrail | Mathematical Formulation & Thresholds | Scientific Rationale |
| :--- | :--- | :--- |
| **Dry-Sand Dielectric Skin Depth** (`ε' = 2.55, ε'' = 0.012`) | $\delta_p = \lambda_0 / (2\pi \varepsilon'')$: **L-band (24 cm)** $\delta_p = 3.18\text{ m}$ (two-way imaging $\approx 0.8\text{--}1.6\text{ m}$); **S-band (9.4 cm)** $\delta_p = 1.24\text{ m}$ ($\approx 0.3\text{--}0.6\text{ m}$) | Explains why thin-sand (`< 2 m`) Selima & Shisr–Dhofar aprons yield authentic buried channels while 10–30 m Western Thar mega-draa return an honest zero. |
| **Multi-Scale Cross-Orbit L-Band + `1,500 m` Erosion (`R18M1`)** | `80 m` multi-looked `DESC + ASC` L-HH, `10 km` NaN-safe nearest-valid background median, `1,500 m` dual-orbit footprint erosion, `|Δσ| <= 9.5 dB`, `L_HH <= −8.0 dB` | Eliminates single-orbit swath-edge median-filter bleed (`7/7` `PC0` ASC halos) and resolves `0.3–3.0 km`-wide buried desert radar rivers flattened by narrow `2.5 km` windows. |
| **Three-Axis Phase Separation + Geofabrik OSM PBF (`R11M4`)** | Dark cross-orbit contrast (`−5.06 to −3.43 dB`) + intermediate 12-day `GUNW` coherence (`0.447–0.598`) + dead-flat GLO-30 (`slope <= 0.58°`, `TPI >= −1.39 m`) + `0.00%` OSM PBF overlap | Isolates all `9/9` buried paleochannels cleanly from active mobile dunes (`Coh 0.10–0.16`), exposed rock/infrastructure (`+3.8..+6.3 dB`), and incised visible wadis (`TPI −4.87..−3.01 m`). |
| **Modality Firewall (`R15M3`)** | $\text{Inputs}(\text{detector}) \cap \{\text{DEM}, \text{slope}, \text{TPI}\} = \emptyset$ | Prevents circular evaluation leakage into Gate 2 Copernicus GLO-30 scoring (retired Gen-2 run `7260013705553772545` at 857 candidates). |
| **Multi-Season Optical Pre-Masking (`R16M1`) & Dry-Sand Centering (`R17M1`)** | Sentinel-2 L2A PB05 (`−0.1` BOA offset) 3-year max $\text{NDVI}_{2024\text{--}2026} \le 0.145$ (thin-sand bare quartz) / $\le 0.14$ (Thar) + dry-sand `Δσ_sub` centering | Eliminates 100% of seasonal cropland confounders and cropland median-centering bias (`−1.11 to −1.82 dB`). |
| **Multi-Archive Coverage (`R17M2`) & Positive-Control Audit (`R18M2`)** | Live CMR + Bhoonidhi census required; `depth_estimate_m: null` without `L − S`; never trust blind-OSM/blind-NDVI legacy controls | Documents 0 non-India S-band granules (`HTTP 404`) and transparently re-tags legacy Round-9 Wadi Howar `C1220/C1430/C1808/C2325` as modern Nile floodplain false positives. |

---

## 3. Complete Archived Proof & Visual Evidence Inventory (112 Unique Proofs)

Every machine-readable audit ledger, cryptographic SHA-256 manifest, Gate 4 visual review log, and high-resolution 300-DPI plate/chip is committed in this repository and rendered in the **[112-Proof WebP Visual Gallery](https://namandhakad712.github.io/Subterra-SAR/gallery.html)** (`348.3 MB` archival PNGs compressed **66.0×** to `5.28 MB` WebP thumbnails + `1800 px` lightbox assets):

| Proof Archive Partition | Count | Tracked Repository Path | Verification Status |
| :--- | :---: | :--- | :--- |
| **Round 18 Hero Publication Plates** | `3` PNG (+ `3` SVG) | `outputs/figures/round18_fig{1,2,3}_*.png` | SHA-256 hashed in `release/v2.0.0/dataset_meta.yaml` |
| **Round 18 Verified Buried Paleochannel Chips** | `9` PNG | `outputs/chips/round18_thin_sand/*-MS-DARK-*` | Zero-abstention audited (`state/round18_gate4_visual_review.jsonl`) |
| **Round 18 Rejected & `R18M2` Erratum Chips** | `25` PNG | `outputs/chips/round18_thin_sand/*.png` | `24` Gate-4 rejected (`7` halos + `17` multiscale) + `1` Nile erratum overview |
| **Hero Publication Plates (Rounds 15–17)** | `4` PNG (+ `4` SVG) | `outputs/figures/round{15,16,17}_fig*.png` | SHA-256 hashed in `release/v1.0.0/` & `release/v2.0.0/` |
| **Archival Round-9 Controls & Funnels** | `8` PNG | `outputs/figures/{sahara,kutch,ladakh}_*live*.png` | Archival `catalog/verified_anomalies.geojson` (`R18M2` annotated) |
| **Round 17 Western Thar Gate 4 Chips** | `8` PNG | `outputs/chips/round17_western_thar/*.png` | Zero-abstention audited (`state/round17_gate4_visual_review.jsonl`) |
| **Round 16 Thar `R01`–`R18` Gate 4 Chips** | `18` PNG | `outputs/chips/round16_r01_r18/*.png` | Zero-abstention audited (`state/gate4_visual_review.jsonl`) |
| **Round 10–11 Sweeps, Round 14 Archive & Calibration** | `37` PNG | `outputs/figures/` & `outputs/chips/round10_034/` | Complete historical falsification & synthetic calibration lineage |
| **Structured Audit Ledgers & Test Suite** | `30+` CSV/JSON/GeoJSON | `catalog/`, `state/`, `outputs/pytest_report.txt` | **326 passed, 4 skipped** (`0` failed) |

---

## 4. Installation, Verification & Authenticated Reproduction

```bash
pip install -e ".[dev,geo,earthdata]"
python3 -m pytest -v                        # 326 passed, 4 skipped (outputs/pytest_report.txt)
subterra-sar scan --target thar_jaisalmer_core --mode live
subterra-sar scan --target kutch_northern_margin --mode live
```

### Live Satellite Archive Credentials (Zero Secrets Committed)
- **NASA Earthdata (`NISAR_L2_GCOV_V1` & `NISAR_L2_GUNW_V1`):** Generate an EDL Bearer JWT at `https://urs.earthdata.nasa.gov` and export `SUBTERRA_EDL_TOKEN` (or `EARTHDATA_TOKEN`). Byte-range HDF5 streaming resolves CloudFront presigned URLs (`HTTP 303`) directly without downloading full multi-gigabyte granules.
- **ISRO Bhoonidhi (`NISAR_SSAR_GCOV` S-Band):** Register at `https://bhoonidhi.nrsc.gov.in` and export `BHOO_USERNAME` and `BHOO_PASSWORD`.

---

## 5. Repository Architecture (`v2.0.0`)

| Path | Role |
| :--- | :--- |
| `catalog/round18_verified_paleochannels.geojson` | **Round 18 strictly verified buried paleochannel catalog (`9` reaches, `28.634 km`, `0.00%` OSM overlap, `depth_estimate_m: null`)** |
| `catalog/round18_target_summary.csv` & `catalog/round18_candidates_audit.csv` | 9-window thin-sand summary (`22,028.32 km²`) & 26-candidate multiscale + Geofabrik OSM PBF audit ledger |
| `src/subterra_sar/discovery/multiscale_lband.py` | Production pure-physics (zero-ML, zero-DEM `R15M3`) multi-scale cross-orbit L-band detector module |
| `docs/ROUND18_SCIENTIFIC_VERDICT.md` | Complete Round 18 scientific verdict, Gate 1–4 breakdown, and `R18M1`/`R18M2` failure analyses |
| `paper/main.pdf` · `paper/main.tex` · `paper/references.bib` | Upgraded `v2.0.0` technical preprint integrating Round 18 discoveries, Thar falsification, and `R18M2` erratum |
| `site/index.html` · `site/gallery.html` · `site/assets/` | GSAP-animated GitHub Pages monograph portal (8-tab explorer) + **112-proof** WebP visual gallery |
| `release/v2.0.0/` & `release/v1.0.0/` | `SubTerra-SAR-Bench` release metadata, dataset cards, release notes, and SHA-256 checksums |
| `catalog/verified_anomalies.geojson` | Archival Round-9 live catalog (`6` features, `C1220–C2325` tagged `FALSIFIED_MODERN_NILE_FLOODPLAIN_ROUND18` under `R18M2`) |
| `catalog/AUDIT_CERTIFICATE.md` & `catalog/AGENT_MEMORY.md` | Cryptographic provenance certificate (`326 passed / 4 local-OSM skipped (330 collected)`) & Generation-5 memory |
| `CITATION.cff` | Machine-readable Citation File Format (`CFF 1.2.0`, `version: 2.0.0`) |

---

## 6. How to Cite SubTerra-SAR (`v2.0.0`)

GitHub parses [`CITATION.cff`](CITATION.cff) directly via the **"Cite this repository"** button.

### BibTeX (Software & `SubTerra-SAR-Bench v2.0.0` Dataset)
```bibtex
@software{subterra_sar_2026_v2,
  author       = {Dhakad, Naman and {SubTerra-SAR Research Collective}},
  title        = {{SubTerra-SAR (v2.0.0 / SubTerra-SAR-Bench): Pure-Physics Multi-Orbit L-Band & Dual-Frequency NISAR Subsurface Paleochannel Discovery and Adversarial Falsification Benchmark}},
  version      = {2.0.0},
  year         = {2026},
  month        = dec,
  publisher    = {GitHub},
  url          = {https://github.com/namandhakad712/Subterra-SAR},
  note         = {Release tag v2.0.0 (superseding v1.0.0); 9 verified buried paleochannels (28.634 km, 0.00% OSM); CC-BY-4.0 dataset / MIT code; 326 passed, 4 skipped}
}
```

### BibTeX (Technical Preprint)
```bibtex
@misc{subterra_sar_2026_preprint,
  author       = {Dhakad, Naman and {SubTerra-SAR Research Collective}},
  title        = {Physics-First Multi-Orbit L-Band and Dual-Frequency NISAR Subsurface Paleochannel Discovery, Thin-Sand Verification, and Adversarial Falsification},
  year         = {2026},
  howpublished = {SubTerra-SAR v2.0.0 Technical Preprint (paper/main.pdf)},
  url          = {https://github.com/namandhakad712/Subterra-SAR/blob/main/paper/main.pdf}
}
```

### APA / Nature Style
> Dhakad, N., & SubTerra-SAR Research Collective. (2026). *SubTerra-SAR (Version 2.0.0 / SubTerra-SAR-Bench): Pure-Physics Multi-Orbit L-Band & Dual-Frequency NISAR Subsurface Paleochannel Discovery and Adversarial Falsification Benchmark* [Computer software & dataset]. GitHub. https://github.com/namandhakad712/Subterra-SAR

### IEEE Style
> N. Dhakad and SubTerra-SAR Research Collective, "SubTerra-SAR (v2.0.0 / SubTerra-SAR-Bench): Pure-Physics Multi-Orbit L-Band & Dual-Frequency NISAR Subsurface Paleochannel Discovery and Adversarial Falsification Benchmark," GitHub Repository, Release v2.0.0, Dec. 2026. [Online]. Available: https://github.com/namandhakad712/Subterra-SAR

---

## 7. Foundational Literature References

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

## 8. Dual Licensing

- **Source Code (`src/`, `tests/`, `site/`):** [MIT License](LICENSE).
- **Benchmark Catalogs, Audit Tables, Visual Plates, Chips & Technical Preprint (`catalog/`, `outputs/`, `release/v2.0.0/`, `release/v1.0.0/`, `paper/`):** CC-BY-4.0.
