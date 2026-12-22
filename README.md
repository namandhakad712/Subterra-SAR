# SubTerra-SAR (`v3.0.0` · `SubTerra-SAR-Bench`)

[![EarthArXiv DOI](https://img.shields.io/badge/EarthArXiv-10.31223%2FX5KV6K-1d4ed8.svg)](https://doi.org/10.31223/X5KV6K)
[![Release](https://img.shields.io/badge/release-v3.0.0-0f766e.svg)](release/v3.0.0/RELEASE_NOTES_v3.0.0.md)
[![Live Monograph & Gallery](https://img.shields.io/badge/GitHub%20Pages-Monograph%20%26%20164--Proof%20Gallery-b45309.svg)](https://namandhakad712.github.io/Subterra-SAR/)
[![Pytest Suite](https://img.shields.io/badge/pytest-360%20passed%20%7C%204%20skipped-16a34a.svg)](outputs/pytest_report.txt)
[![Verified Buried Paleochannels](https://img.shields.io/badge/verified%20buried-22%20reaches%20(73.814%20km%2C%200%25%20OSM)-0f766e.svg)](catalog/round20_oman_nejd_watershed.geojson)
[![Visual Proof Archive](https://img.shields.io/badge/visual%20proofs-164%20PNG%20plates%20%26%20chips-7c3aed.svg)](https://namandhakad712.github.io/Subterra-SAR/gallery.html)
[![Code License](https://img.shields.io/badge/code-MIT-475569.svg)](LICENSE)
[![Dataset License](https://img.shields.io/badge/dataset-CC--BY--4.0-475569.svg)](release/v3.0.0/DATASET_CARD.md)

**Pure-physics multi-mission L-band (`24 cm` NISAR + `22.9 cm` ALOS-2 PALSAR-2) and dual-frequency (`L/S-band` + quad-pol `QPDH`) subsurface paleochannel discovery, official HDF5 NESZ scaling, post-cyclone hydro-radar dynamics, five-gate adversarial physical falsification, and cryptographically provenanced Earth-science benchmarking.**

> **Release `v3.0.0` Scientific Verdict (2026-12-21 · EarthArXiv DOI [`10.31223/X5KV6K`](https://doi.org/10.31223/X5KV6K) · Rounds 18–20b):**
> Across **19 unique hyper-arid thin-sand and active-dune windows totaling 46,278.52 km²** (**41,361.96 km²** bare sand) in the **Eastern Sahara**, **Libya**, and **southern Rub' al Khali**, a strictly **zero-ML, zero-DEM-input (`R15M3`)** multi-scale cross-orbit L-band NISAR pipeline verifies **22 strictly optically invisible buried paleochannels totaling 73.814 km**: **6** in the **Eastern Sahara Selima Sand Sheet (`24.935 km`)** (`S2-C863` `3.264 km` from `v2.0.0`/Round 18 + **5** Northern Selima `S5` reaches `21.671 km` unlocked by `5 MHz Mode 0005 NASV`) and **16** across the contiguous **7-tile, 17,133.54 km² Oman Dhofar–Nejd watershed (`48.879 km`)** (`8 A3` reaches `25.370 km` from `v2.0.0`/Round 18 [`28.634 km` with `S2`], `2 A3E` reaches `7.074 km`, and `6 A3NE` reaches `16.435 km`). Every reach clears Geofabrik OSM PBF Gate 1 with **`0.00%` overlap** (`150 m` & `100 m`), `depth_estimate_m: null` (`R17M2`), **100%** 6-panel Gate 4 visual inspection (**79/79** thin-sand chips across Rounds 18–20, zero abstentions), and **11-year multi-mission confirmation** against 2015–2021 JAXA ALOS-2 PALSAR-2 (`r = 0.9324–0.9808`, median `0.9610`; zero-clamp-excluded `r_nz > r_all` on **22/22**; **16** newly mapped Oman extensions vs. **6** Selima confirmations). Official NISAR HDF5 `noiseEquivalentBackscatter` extraction proves `20 MHz Mode 2005 DHDH` (`NESZ = −21.858 dB`, `SNR = +1.05 dB`, `0` verified) clips dark radar rivers whereas `5 MHz Mode 0005 NASV` (`NESZ = −30.559 / −33.732 dB`, `SNR = +3.91 / +6.22 dB`) restores radiometric linearity (`r = 0.9437`) and unlocks `21.671 km` at `S5` while `Kufrah (K1)` yields an honest `0/13` (**`R20M1`**). Eight-epoch `2015–2026` hydro-radar tracking resolves post-2018 contrast collapse via `−2.79 to −3.84 dB` HH / `−2.86 to −3.72 dB` HV post-cyclone interfluve attenuation while channel cores drift `<= 0.59 dB`, local incidence (`linci`) drifts `0.0°`, and Selima stays invariant (`< 0.36 dB`) ahead of 2026 dry recovery (**`R20M2`**). All earlier **`v1.0.0`** and **`v2.0.0`** baselines—the formal **`R18M2`** lower Wadi Howar Nile-floodplain erratum, **0/18** Thar `R01`–`R18` S-band ML survivors, **0/9** live `R01`–`R09` `L − S` in-band (`QPDH α = 74.79°–81.36°`), and **349.20 km²** Western Thar `WT1`–`WT3` honest zero (`219` online Bhoonidhi S-band vs. `0` Sahara/Arabia)—remain archived and verified.

### Navigation & Key Deliverables
- **EarthArXiv Preprint (Version 2 · `v3.0.0`):** [DOI `10.31223/X5KV6K`](https://doi.org/10.31223/X5KV6K) · [`paper/main.pdf`](paper/main.pdf) · [`paper/main.tex`](paper/main.tex) · [`paper/references.bib`](paper/references.bib)
- **Interactive Monograph Portal (11-Tab Evidence Explorer):** [GitHub Pages Monograph (`site/index.html`)](https://namandhakad712.github.io/Subterra-SAR/)
- **164-Proof Optimized Visual Gallery (WebP + 4× Zoom Lightbox):** [Visual Proof Gallery (`site/gallery.html`)](https://namandhakad712.github.io/Subterra-SAR/gallery.html)
- **Verified Buried Paleochannel Catalogs & Verdicts:** [`catalog/round20_oman_nejd_watershed.geojson`](catalog/round20_oman_nejd_watershed.geojson) · [`catalog/round20_selima_s5_nasv_verified.geojson`](catalog/round20_selima_s5_nasv_verified.geojson) · [`catalog/round18_verified_paleochannels.geojson`](catalog/round18_verified_paleochannels.geojson) · [`docs/ROUND20_SCIENTIFIC_VERDICT.md`](docs/ROUND20_SCIENTIFIC_VERDICT.md) · [`docs/ROUND19_SCIENTIFIC_VERDICT.md`](docs/ROUND19_SCIENTIFIC_VERDICT.md) · [`docs/ROUND18_SCIENTIFIC_VERDICT.md`](docs/ROUND18_SCIENTIFIC_VERDICT.md)
- **Cryptographic Provenance & Release Archives:** [`catalog/AUDIT_CERTIFICATE.md`](catalog/AUDIT_CERTIFICATE.md) · [`release/v3.0.0/DATASET_CARD.md`](release/v3.0.0/DATASET_CARD.md) · [`release/v3.0.0/dataset_meta.yaml`](release/v3.0.0/dataset_meta.yaml) · archival [`release/v2.0.0/`](release/v2.0.0/DATASET_CARD.md) & [`release/v1.0.0/`](release/v1.0.0/DATASET_CARD.md)
- **Citation & Session Memory:** [`CITATION.cff`](CITATION.cff) · [`catalog/AGENT_MEMORY.md`](catalog/AGENT_MEMORY.md)

---

## 1. Quantitative Empirical Summary (`v3.0.0` + Archival `v2.0.0` & `v1.0.0`)

| Benchmark / Audit Partition | Study Region & Scope | Ground-Truth Quantitative Metrics | Epistemic Verdict |
| :--- | :--- | :--- | :--- |
| **v3.0.0 Verified Buried Inventory (R18–R20b)** | 19 Sahara & Arabia windows (`46,278.52 km²`; `41,361.96 km²` bare sand) | **22** optically invisible dark buried reaches (**`73.814 km`**): `6` Sahara (`24.935 km`) + `16` Oman Nejd (`48.879 km`); `11-yr ALOS-2/NISAR r = 0.9324–0.9808` (`r_nz > r_all` on `22/22`); `OSM 150m/100m = 0.00%`; `79/79` Gate 4 chips | **VERIFIED (`22/22`, `depth = null`)** |
| **Mode 0005 NASV vs. 2005 NESZ (`R20M1`)** | Northern Selima (`S5`) & Kufrah (`K1`) | Official HDF5 NESZ `−21.858 dB` (`Mode 2005`, `0` ver.) vs. `−30.559 / −33.732 dB` (`Mode 0005 NASV`, `SNR +3.91/+6.22 dB`, `r = 0.9437`, unlocks `5` reaches = `21.671 km`); `K1` replicates (`r = 0.9242`) with `0/13` FP | **BREAKTHROUGH (`R20M1`)** |
| **7-Tile Oman Dhofar–Nejd Watershed** | `A3W, A3N, A3, A3S, A3E, A3NE, A3EE` (`17,133.54 km²`) | `16` verified reaches (`48.879 km`: `8 A3`, `2 A3E`, `6 A3NE`); `0` verified in `A3W/A3N` (mobile dunes `Coh 0.31–0.44`), `A3S` (karst), and `A3EE` (exposed bedrock); `0.0%` 300 m GLO-30 D8 overlap on `9/9` R18/19 & `6/7` R20 reaches | **16 NEWLY MAPPED EXTENSIONS** |
| **Post-Cyclone Hydro-Radar Transient (`R20M2`)** | `16` Oman reaches vs. Selima `S2-C863` (`2015–2026`, `136` reach-epochs) | `120 VALID`, `16` Oman 2016 `JAXA_MOSAIC_GAP`; Oman interfluve drop `−2.79 to −3.84 dB` HH & `−2.86 to −3.72 dB` HV (`2019–2021`), core `<= 0.59 dB`, `linci` drift `0.0°`, Selima `< 0.36 dB`; `2020-01-15` pre-ARB01 | **MECHANISM PROVEN (`R20M2`)** |
| **Round 18 Baseline (`v2.0.0`) & Active-Dune Controls** | 9 windows (`22,028.32 km²`; `21,065.93 km²` bare sand = `95.63%`) | **9** buried reaches (`28.634 km`: `1` Selima + `8` Shisr–Dhofar); `A1/A4` active dunes `Coh 0.10–0.16`, `0/0` FP | **VERIFIED (`9/9`) & PASS (`0/0` FP)** |
| **Archival Round-9 Wadi Howar Erratum (`R18M2`)** | Lower Wadi Howar (`C1220`, `C1430`, `C1808`, `C2325`) | Geofabrik OSM PBF 150 m overlap `73.10%` (`0.0 m` Nile), `69.40%` (`0.0 m` farmland), `2.67%`, `11.36%`; `NDVI 0.22–0.44`, `Coh 0.127–0.238` | **FALSIFIED ERRATUM (`R18M2`)** |
| **Round 16 Thar `R01`–`R18` & Round 17 Western Thar `WT1`–`WT3` (`v1.0.0`)** | `5` Thar corridors (`23.42 km`) + `1,728 km²` (`349.20 km²` dry sand) | `0/18` five-gate survivors, `0/9` live `L − S` (`QPDH α = 74.8°–81.4°`), `0/8` `WT1` Gate 4 (`0.12–0.45 km` max span); `219` Bhoonidhi S-band vs. `0` Sahara/Arabia (`R17M2`); Kutch `C049/C596` L-only surface | **0/18 Falsified & Honest Zero** |

![Official NISAR HDF5 NESZ Unlock: 5 MHz Mode 0005 NASV vs 20 MHz Mode 2005 DHDH](outputs/figures/round20_fig1_nasv_vs_2005_nesz_unlock.png)

![7-Tile Oman Dhofar-Nejd Buried Watershed Mosaic (17,133.54 km2, 16 Reaches)](outputs/figures/round20_fig2_oman_east_extension_mosaic.png)

![Multi-Epoch Post-Cyclone Sand-Mantle Attenuation Transient (2015-2026)](outputs/figures/round20_fig3_cyclone_mekunu_hydro_radar_transient.png)

---

## 2. Electromagnetic Formulation & Institutional Failure-Memory Guardrails (Generation 6)

SubTerra-SAR enforces nine binding methodological invariants extracted from empirical failure audits across Rounds 10–20 (`state/memory/3_failure_registry.yaml`, `generation = 6`):

| Physical Law / Guardrail | Mathematical Formulation & Thresholds | Scientific Rationale |
| :--- | :--- | :--- |
| **Dry-Sand Dielectric Skin Depth** (`ε' = 2.55, ε'' = 0.012`) | $\delta_p = \lambda_0 / (2\pi \varepsilon'')$: **L-band (24 cm)** $\delta_p = 3.18\text{ m}$ (imaging $\approx 0.8\text{--}1.6\text{ m}$); **S-band (9.4 cm)** $\delta_p = 1.24\text{ m}$ ($\approx 0.3\text{--}0.6\text{ m}$) | Explains thin-sand (`< 2 m`) Sahara/Oman discoveries vs. Western Thar 10–30 m mega-draa honest zero. |
| **Official HDF5 NESZ Bandwidth Law (`R20M1`)** | $\Delta\text{NESZ}_{\text{BW}} = 10\log_{10}(5/20) = -6.02\text{ dB}$ plus single-pol duty-cycle & incidence-angle gain (`-21.86 dB` Mode 2005 -> `-30.56/-33.73 dB` Mode 0005 NASV) | Prevents false-negative thermal-noise clipping of ultra-dark sand-filled paleochannels (`sigma0 < -25 dB`). |
| **Antecedent Hyper-Aridity Window (`R20M2`)** | Screen ERA5 365-day rainfall; avoid `1–3 yr` post-cyclone windows after `> 100 mm` extreme desert rainfalls | Avoids `-2.79 to -3.84 dB` HH / `-2.86 to -3.72 dB` HV interfluve vadose-moisture attenuation transients. |
| **Multi-Scale Cross-Orbit L-Band + `1,500 m` Erosion (`R18M1`)** | `80 m` multi-looked `DESC + ASC`, `10 km` NaN-safe nearest-valid background median, `1,500 m` dual-orbit erosion, uniform triplicate `N=10,000` MC (`p < 0.001` on seeds `42, 123, 999`) | Eliminates swath-edge median bleed (`7/7` `PC0` halos) and resolves `0.3–3.0 km`-wide buried radar rivers. |
| **Modality Firewall (`R15M3`) & Optical/OSM Gates (`R11M4`, `R16M1`)** | Zero ML, zero DEM detector inputs; `NDVI_max_3yr <= 0.145` (PB05); coverage-verified Geofabrik OSM PBF (`0.00%` overlap); 100% Gate 4 visual inspection (`0` abstentions) | Prevents DEM-to-Gate-2 leakage (retired Gen-2 `7260013705553772545`) and seasonal cropland/infrastructure aliasing. |
| **Dry-Sand Centering (`R17M1`), Multi-Archive Census (`R17M2`) & Positive-Control Audit (`R18M2`)** | Dry-sand `Δσ_sub` centering; `depth_estimate_m: null` without simultaneous `L − S`; formal erratum on blind-OSM/NDVI legacy controls | Eliminates cropland bias (`-1.11..-1.82 dB`), documents `0` non-India S-band granules, and flags legacy Round-9 Wadi Howar features transparently. |

---

## 3. Complete Archived Proof & Visual Evidence Inventory (164 Unique Proofs)

Every machine-readable audit ledger, cryptographic SHA-256 manifest, Gate 4 visual review log, and high-resolution 300-DPI plate/chip is committed in this repository and rendered in the **[164-Proof WebP Visual Gallery](https://namandhakad712.github.io/Subterra-SAR/gallery.html)** (`447.7 MB` archival PNGs compressed **52.4×** to `8.54 MB` WebP thumbnails + `1800 px` lightbox assets):

| Proof Archive Partition | Count | Tracked Repository Path | Verification Status |
| :--- | :---: | :--- | :--- |
| **Rounds 19–20b Hero Publication Plates** | `6` PNG | `outputs/figures/round{19,20}_fig{1,2,3}_*.png` | SHA-256 hashed in `release/v3.0.0/dataset_meta.yaml` |
| **Rounds 19–20b Verified Buried Paleochannel Chips** | `13` PNG | `outputs/chips/round19_watershed/` & `outputs/proofs/round20_gate4_*.png` | `1` R19 (`A3E-C1275`) + `12` R20 (`A3E-C2243`, `5 S5`, `6 A3NE`) |
| **Rounds 19–20b Gate 4 Rejected Chips** | `33` PNG | `outputs/chips/round19_watershed/` & `outputs/proofs/round20_gate4_*.png` | `7` R19 + `26` R20 zero-abstention rejections (`K1`, `A3EE`, `S5`, `A3NE`, `A3W/N/S`) |
| **Round 18 Hero Plates & Chips (`v2.0.0` Archive)** | `37` PNG | `outputs/figures/round18_fig*.png` & `outputs/chips/round18_thin_sand/` | `3` plates + `9` verified buried + `24` rejected + `1` `R18M2` erratum overview |
| **Rounds 7–17 Plates, Sweeps & Gate 4 Chips (`v1.0.0` Archive)** | `75` PNG | `outputs/figures/` & `outputs/chips/round{10_034,16_r01_r18,17_western_thar}/` | Complete Thar `R01`–`R18`, `WT1`, Kutch, Ladakh & synthetic lineage |
| **Structured Audit Ledgers & Test Suite** | `40+` CSV/JSON/GeoJSON | `catalog/`, `state/`, `outputs/pytest_report.txt` | **360 passed, 4 skipped** (`0` failed) |

---

## 4. Installation, Verification & Authenticated Reproduction

```bash
pip install -e ".[dev,geo,earthdata]"
python3 -m pytest -v                        # 360 passed, 4 skipped (outputs/pytest_report.txt)
subterra-sar scan --target thar_jaisalmer_core --mode live
subterra-sar scan --target kutch_northern_margin --mode live
```

### Live Satellite Archive Credentials (Zero Secrets Committed)
- **NASA Earthdata (`NISAR_L2_GCOV_V1` & `NISAR_L2_GUNW_V1`):** Generate an EDL Bearer JWT at `https://urs.earthdata.nasa.gov` and export `SUBTERRA_EDL_TOKEN` (or `EARTHDATA_TOKEN`). Byte-range HDF5 streaming resolves CloudFront presigned URLs (`HTTP 303`) directly without downloading full multi-gigabyte granules.
- **ISRO Bhoonidhi (`NISAR_SSAR_GCOV` S-Band):** Register at `https://bhoonidhi.nrsc.gov.in` and export `BHOO_USERNAME` and `BHOO_PASSWORD`.

---

## 5. Repository Architecture (`v3.0.0`)

| Path | Role |
| :--- | :--- |
| `catalog/round20_oman_nejd_watershed.geojson` | **7-tile (`17,133.54 km²`) Oman Dhofar–Nejd watershed catalog (`16` verified reaches, `48.879 km`, GLO-30 D8 props, `3` inferred connectors, `7` tile footprints)** |
| `catalog/round20_selima_s5_nasv_verified.geojson` | **Northern Selima `S5` 5 MHz `Mode 0005 NASV` verified catalog (`5` reaches, `21.671 km`)** |
| `catalog/round20_nasv_vs_2005_nesz_benchmark.csv` & `round20_cyclone_hydro_radar_timeseries.csv` | Official HDF5 NESZ benchmark (`11` rows, `R20M1`) & 8-epoch `2015–2026` hydro-radar time series (`136` reach-epochs, `R20M2`) |
| `catalog/round18_verified_paleochannels.geojson` & `round19_alos_nisar_11yr_validation.csv` | Round 18 core verified catalog (`9` reaches, `28.634 km`) & Round 19 11-year ALOS-2/NISAR + novelty ledgers |
| `docs/ROUND20_SCIENTIFIC_VERDICT.md` · `ROUND19_SCIENTIFIC_VERDICT.md` · `ROUND18_SCIENTIFIC_VERDICT.md` | Complete scientific verdicts, Gate 1–4 tables, and `R18M1`/`R18M2`/`R20M1`/`R20M2` physical proofs |
| `paper/main.pdf` · `paper/main.tex` · `paper/references.bib` | EarthArXiv Version 2 preprint (`DOI 10.31223/X5KV6K`, 14 pages, 24 verified references) |
| `site/index.html` · `site/gallery.html` · `site/assets/` | GSAP-animated GitHub Pages monograph portal (11-tab explorer) + **164-proof** WebP visual gallery |
| `release/v3.0.0/` · `release/v2.0.0/` · `release/v1.0.0/` | `SubTerra-SAR-Bench` release metadata, dataset cards, release notes, and SHA-256 checksums |
| `catalog/AUDIT_CERTIFICATE.md` & `catalog/AGENT_MEMORY.md` | Cryptographic provenance certificate (`360 passed / 4 local-OSM skipped`) & Generation-6 memory |
| `CITATION.cff` | Machine-readable Citation File Format (`CFF 1.2.0`, `version: 3.0.0`, `doi: 10.31223/X5KV6K`) |

---

## 6. How to Cite SubTerra-SAR (`v3.0.0` · DOI `10.31223/X5KV6K`)

GitHub parses [`CITATION.cff`](CITATION.cff) directly via the **"Cite this repository"** button.

### BibTeX (EarthArXiv Preprint — Version 2 / `v3.0.0`)
```bibtex
@article{dhakad_subterra_sar_2026_eartharxiv,
  author       = {Dhakad, Naman},
  title        = {SubTerra-SAR: Pure-Physics Multi-Mission L-Band and Dual-Frequency (L/S-Band) NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Five-Gate Adversarial Falsification},
  journal      = {EarthArXiv (Non-Peer-Reviewed Preprint, Version 2; SubTerra-SAR v3.0.0)},
  year         = {2026},
  doi          = {10.31223/X5KV6K},
  url          = {https://doi.org/10.31223/X5KV6K}
}
```

### BibTeX (Software & `SubTerra-SAR-Bench v3.0.0` Dataset)
```bibtex
@software{dhakad_subterra_sar_2026_v3,
  author       = {Dhakad, Naman},
  title        = {{SubTerra-SAR (v3.0.0 / SubTerra-SAR-Bench): Pure-Physics Multi-Mission L-Band & Dual-Frequency NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Adversarial Falsification}},
  version      = {3.0.0},
  year         = {2026},
  month        = dec,
  publisher    = {GitHub / EarthArXiv},
  doi          = {10.31223/X5KV6K},
  url          = {https://github.com/namandhakad712/Subterra-SAR},
  note         = {Release tag v3.0.0 (superseding v2.0.0 & v1.0.0); 22 verified buried paleochannels (73.814 km, 0.00% OSM); 164 WebP proofs; CC-BY-4.0 dataset / MIT code; 360 passed, 4 skipped}
}
```

### APA / Nature Style
> Dhakad, N. (2026). *SubTerra-SAR: Pure-Physics Multi-Mission L-Band and Dual-Frequency (L/S-Band) NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Five-Gate Adversarial Falsification* (Version 2 / Release v3.0.0). EarthArXiv. https://doi.org/10.31223/X5KV6K

### IEEE Style
> N. Dhakad, "SubTerra-SAR: Pure-Physics Multi-Mission L-Band and Dual-Frequency (L/S-Band) NISAR Subsurface Paleochannel Discovery, Official NESZ Scaling, Post-Cyclone Hydro-Radar Dynamics, and Five-Gate Adversarial Falsification," EarthArXiv Preprint Version 2 (Release v3.0.0), Dec. 2026, doi: 10.31223/X5KV6K.

---

## 7. Foundational Literature References

All foundational radar-penetration, polarimetric decomposition, paleohydrology, and Arabian Sea cyclone citations match `paper/references.bib` verbatim (24 verified entries), including:

1. **McCauley, J. F. et al.** (1982). Subsurface valleys and geoarcheology of the eastern Sahara revealed by shuttle radar. *Science*, 218(4576), 1004–1020. `doi:10.1126/science.218.4576.1004`
2. **Elachi, C., Roth, L. E., & Schaber, G. G.** (1984). Spaceborne radar subsurface imaging in hyperarid regions. *IEEE Trans. Geosci. Remote Sens.*, GE-22(4), 383–388. `doi:10.1109/TGRS.1984.350641`
3. **Schaber, G. G. et al.** (1986). Shuttle imaging radar: physical controls on signal penetration and subsurface scattering in the eastern Sahara. *IEEE Trans. Geosci. Remote Sens.*, GE-24(4), 603–623. `doi:10.1109/TGRS.1986.289677`
4. **McCauley, J. F. et al.** (1986). Paleodrainages of the Eastern Sahara — the radar rivers revisited. *IEEE Trans. Geosci. Remote Sens.*, GE-24(4), 624–648. `doi:10.1109/TGRS.1986.289678`
5. **Cloude, S. R., & Pottier, E.** (1997). An entropy based classification scheme for land applications of polarimetric SAR. *IEEE Trans. Geosci. Remote Sens.*, 35(1), 68–78. `doi:10.1109/36.551935`
6. **Paillou, P. et al.** (2010). Mapping subsurface geology in Sahara using L-band SAR: first results from the ALOS/PALSAR imaging radar. *IEEE JSTARS*, 3(4), 632–636. `doi:10.1109/jstars.2010.2056915`
7. **Paillou, P.** (2017). Mapping palaeohydrography in deserts: contribution from space-borne imaging radar. *Water*, 9(3), 194. `doi:10.3390/w9030194`
8. **Wiig, F. et al.** (2018). Mapping a subsurface paleochannel in the Arabian Desert using L-band SAR. *Geosciences*, 8(9), 334. `doi:10.3390/geosciences8090334`
9. **Saleh, A. et al.** (2025). Intensifying tropical cyclones in the Arabian Sea replenish depleting aquifers. *Communications Earth & Environment*, 6, 513. `doi:10.1038/s43247-025-02493-w`
10. **Biswas, R. et al.** (2025). Reconstruction of the lost Saraswati river course and its associated palaeochannels using multi-resolution SAR and MSS images. *Remote Sens. Appl.: Soc. Environ.*, 38, 101559. `doi:10.1016/j.rsase.2025.101559`

---

## 8. Dual Licensing

- **Source Code (`src/`, `tests/`, `site/`):** [MIT License](LICENSE).
- **Benchmark Catalogs, Audit Tables, Visual Plates, Chips & Technical Preprint (`catalog/`, `outputs/`, `release/v3.0.0/`, `release/v2.0.0/`, `release/v1.0.0/`, `paper/`):** CC-BY-4.0.
