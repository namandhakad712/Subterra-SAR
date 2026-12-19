# SubTerra-SAR (`v1.0.0` · `SubTerra-SAR-Bench`)

[![Release](https://img.shields.io/badge/release-v1.0.0-2563eb.svg)](release/v1.0.0/RELEASE_NOTES_v1.0.0.md)
[![Tests](https://img.shields.io/badge/pytest-310%20passed%20%7C%204%20skipped-16a34a.svg)](outputs/pytest_report.txt)
[![Verified Catalog](https://img.shields.io/badge/live%20catalog-6%20Round--9%20features%20(depth%3Dnull)-0f766e.svg)](catalog/verified_anomalies.geojson)
[![Code License](https://img.shields.io/badge/code-MIT-64748b.svg)](LICENSE)
[![Dataset License](https://img.shields.io/badge/dataset-CC--BY--4.0-64748b.svg)](release/v1.0.0/DATASET_CARD.md)

Dual-frequency (**L-band 24 cm** + **S-band 9.4 cm**) and full quad-polarimetric (**`QPDH`**) **NISAR subsurface paleochannel discovery**, five-gate adversarial falsification, modality-firewall auditing, and cryptographically provenanced benchmarking.

> **Release `v1.0.0` Scientific Verdict (2026-12-19, Frozen Round 17 Checkpoint):**
> Across live authenticated NASA Earthdata (`NISAR_L2_GCOV_V1`) and ISRO Bhoonidhi (`NISAR_SSAR_GCOV`) campaigns (Rounds 6–17), SubTerra-SAR recovers **4/4** documented segments of the lower Wadi Howar positive control in the Eastern Sahara (`L = 2.67–6.80 km`, `SI = 1.17–1.66`, `p = 9.99e-4`) and **2** L-only surface geomorphic detections on the northern Great Rann of Kutch margin (`C049`, `C596`; live same-date `|L − S| ≈ 1.0 dB`). Full five-gate physical auditing of all **18 Round-14 Thar S-band ML reaches (`R01`–`R18`)** falsified **18/18 (`0/18` survivors)**, independently confirmed by live same-second dual-band `L − S` and `QPDH` measurements on `R01`–`R09` (**0/9** inside `[3.5, 9.5] dB`; `|L − S| = 1.010–2.223 dB`; `QPDH` dihedral double-bounce `α = 74.8°–81.4°` on `R06/R07/R09`). A pure-physics, **zero-ML**, **zero-DEM-input (`R15M3`)** dual-band `L − S` + `QPDH` scan across **1,728 km²** of the hyper-arid Western Thar Sand Sea (**349.20 km²** unmasked `NDVI_max_3yr <= 0.14` outside 150 m live OSM) yielded an **honest zero** (**0** narrow-scale, **0/18** broad-scale, **0/8** Gate 4 visual survivors; max `|L − S| >= 3.5 dB` connected-component span **0.12–0.45 km** vs. `2.0 km` gate), consistent with active 10–30 m mega-draa sand cover exceeding L-band imaging depth (~0.8–1.6 m). The verified live catalog (`catalog/verified_anomalies.geojson`) remains untouched at **6 Round-9 features** (`depth_estimate_m: null`).

**Quick Links:** [8-Page Rewritten Preprint (`paper/main.pdf`)](paper/main.pdf) · [Interactive Project Showcase (`site/index.html`)](site/index.html) · [Audit Certificate (`catalog/AUDIT_CERTIFICATE.md`)](catalog/AUDIT_CERTIFICATE.md) · [`SubTerra-SAR-Bench` Dataset Card](release/v1.0.0/DATASET_CARD.md) · [Release Notes `v1.0.0`](release/v1.0.0/RELEASE_NOTES_v1.0.0.md) · [Round 18 Session Bootstrap](HANDOFF_ROUND18_NEW_SESSION.md)

---

## 1. Headline Empirical Summary (`v1.0.0`)

| Benchmark / Audit Partition | Scope | Key Verified Metrics | Honest Verdict |
| --- | --- | --- | --- |
| **Eastern Sahara Positive Control** (`sahara_selima_wadihowar`) | Lower Wadi Howar documented radar river | **4/4** segments (`C1220`, `C1430`, `C1808`, `C2325`); `L = 2.67–6.80 km`, `SI = 1.17–1.66`, `p = 9.99e-4` | **PASS** (0 Bhoonidhi S-band -> `depth = null`) |
| **Great Rann of Kutch** (`kutch_northern_margin`) | Allah Bund northern margin | **2** L-only features (`C049`, `C596`); live same-date `|L − S| ≈ 1.0 dB` (3.6–4.8% in band) | **L-Only Surface Geomorphic** (`depth = null`) |
| **Multi-Archive Dual-Band Census (`R17M2`)** | Western Thar, Rub' al Khali, Wadi Howar | Western Thar: **26 L (6 QPDH) / 219 S**; Rub' al Khali: **183 L / 0 S**; Wadi Howar: **66 L / 0 S** (`HTTP 404`) | Simultaneous `L − S` currently India/Thar only |
| **Thar `R01`–`R18` Five-Gate Audit (Rounds 14–17)** | 5 Thar corridors (`23.42 km` local / `23.55 km` cloud) | Funnel: `18 -> 12 OSM -> 10 GLO-30 -> 4 1km-GST -> 0 S2-3yr-NDVI -> 0 Gate-4`; live `R01`–`R09`: **0/9** in `[3.5, 9.5] dB`, `QPDH α = 74.8°–81.4°` (`R06/R07/R09`) | **0 / 18 Falsified** (surface confounders) |
| **Western Thar Dual-Band & QPDH Scan (`WT1`–`WT3`)** | `1,728 km²` (`349.20 km²` dry sand `NDVI_max_3yr <= 0.14`) | Zero ML, zero DEM input (`R15M3`); **0** narrow, **0/18** broad, **0/8** Gate 4 visual; max `|Δ| >= 3.5 dB` span **0.12–0.45 km** | **Honest Zero** (10–30 m dunes > L-band depth) |

![Round 17 Dual-Band L-S and Full Quad-Pol Western Thar Audit Plate](outputs/figures/round17_fig1_western_thar_dualband_ls_qpdh_plate.png)

---

## 2. Scientific Core & Binding Guardrails

| Quantity / Rule | Formulation / Enforcement |
| --- | --- |
| **Dry-sand skin depth** (`ε' = 2.55, ε'' = 0.012`) | `δ_p = λ_0 / (2π ε'')` — L-band (24 cm): **3.18 m** (imaging ~0.8–1.6 m); S-band (9.4 cm): **1.24 m** (imaging ~0.3–0.6 m) |
| **Dry-sand centered dual-band differential (`R17M1`)** | `Δσ_sub = 10 log10(Span_L) − 10 log10(Span_S) − b_dry`, centered strictly on unmasked dry sand (`NDVI_max_3yr <= 0.14`, outside 150 m OSM) |
| **Dry-sand penetration band-pass** | `3.5 <= |Δσ_sub| <= 9.5 dB` and `L_HH <= −8.0 dB`; depth `d = |Δσ_sub| δ_p / 17.37` computed only for verified in-band survivors |
| **Full `3×3` Pauli `[T_3]` Cloude–Pottier `H / α`** | Surface Bragg/rough-bed `α < 42°`, volume `42°–55°` (high `H`), dihedral double-bounce `α > 60°` (exposed `R06/R07/R09` at `74.8°–81.4°`) |
| **Modality Firewall (`R15M3`)** | DEM elevation, slope, and TPI are **strictly banned** from radar detector inputs whenever Gate 2 evaluates on Copernicus GLO-30 (Gen-2 `7260013705553772545` retired at 857 candidates) |
| **Multi-Season Optical Pre-Masking (`R16M1`)** | 2024–2026 Sentinel-2 L2A PB05 (`-0.1` offset) 3-year max `NDVI <= 0.14` (strict) / `< 0.18` required to eliminate seasonal cropland |

---

## 3. Five-Gate Physical Falsification Funnel (`R01`–`R18`, Rounds 16–17)

| Falsification Stage | Surviving Reaches | Key Empirical Finding |
| --- | :---: | --- |
| Round 14 S-Band Unseen-T2 (Candidate 463) | **18 / 18** | 23.42 km local / 23.55 km cloud across 5 Thar corridors |
| + Gate 1: Live Overpass OSM (`100 m` buffer, `< 15%`) | **12 / 18** | Rejects `R01, R02, R05, R07, R09` (`power=line`, 0–6.1 m) & `R08` (`railway=rail`, 36.7 m) |
| + Gate 2: Copernicus GLO-30 Strict (`slope <= 3.5°`, `TPI <= +2.0 m`) | **10 / 18** | Rejects `R14` (`+3.08 m` sand mound) & `R06` (`+2.34 m`) |
| + Gate 2.5: 1 km Flanking GST & Interdune Periodicity | **4 / 18** | Flags all 4/4 Pugal troughs (`R10`–`R13`, `-4.29` to `-5.14 m`) + `R01, R15, R17` |
| + Gate 3: Sentinel-2 L2A 3-Yr Max NDVI (2024–2026, `< 0.18`) | **0 / 18** | Every reach greens seasonally (`NDVI_max_3yr = 0.186–0.768`) |
| + Gate 4: 18/18 Six-Panel Visual Audit (10 m Dry RGB) | **0 / 18** | 8 farms, 4 exposed white playas, 4 village/expressway troughs (`R16`), 1 mound, 1 visible wash (`R03`) |
| + Round 17 Live Same-Second `L − S` + `QPDH` (`R01`–`R09`) | **0 / 9** | `|L − S| = 1.010–2.223 dB` (0–2.5% in band); dihedral double-bounce `α = 74.8°–81.4°` on `R06/R07/R09` |

![Round 16 Five-Gate Physical Falsification Summary Plate](outputs/figures/round16_fig1_r01_r18_physical_falsification_plate.png)

---

## 4. Install, Verify & Reproduce

```bash
pip install -e ".[dev,geo,earthdata]"
python -m pytest -v                         # 310 passed / 4 local-OSM skipped (outputs/pytest_report.txt)
subterra-sar scan --target thar_jaisalmer_core --mode live
subterra-sar scan --target kutch_northern_margin --mode live
```

### Authenticated Live Data Access (Zero Credentials Committed)
- **NASA Earthdata (NISAR L-band `NISAR_L2_GCOV_V1`):** Generate an EDL Bearer JWT at `https://urs.earthdata.nasa.gov` and export `SUBTERRA_EDL_TOKEN` (or `EARTHDATA_TOKEN`). Byte-range HDF5 streaming resolves CloudFront presigned URLs directly (`HTTP 303`).
- **ISRO Bhoonidhi (NISAR S-band `NISAR_SSAR_GCOV`):** Export `BHOO_USERNAME` and `BHOO_PASSWORD` (free registration at `https://bhoonidhi.nrsc.gov.in`). Client (`src/subterra_sar/ingest/bhoonidhi.py`) enforces rate limits and never logs secrets.

---

## 5. Repository Map (`v1.0.0`)

| Path | Content |
| --- | --- |
| `paper/main.pdf` · `paper/main.tex` · `paper/references.bib` | Cleanly rewritten 8-page journal-grade preprint (3 figures, 4 tables, 12 verified CrossRef references) |
| `release/v1.0.0/` | `SubTerra-SAR-Bench v1.0.0` metadata (`dataset_meta.yaml` with SHA-256 checksums, `DATASET_CARD.md`, `RELEASE_NOTES_v1.0.0.md`) |
| `HANDOFF_ROUND18_NEW_SESSION.md` | Self-contained Round 18 bootstrap for thin-sand (`< 2 m`) Sahara/Arabia L-band `QPDH` + InSAR coherence |
| `site/index.html` | Publication-grade interactive project showcase & evidence explorer |
| `catalog/verified_anomalies.geojson` | Frozen Round-9 live verified catalog (**6 features**, all `depth_estimate_m: null`) |
| `catalog/round17_r01_r09_live_dualband_audit.csv` | Live same-second dual-band `L − S` & `QPDH` audit of `R01`–`R09` (+ SHA-256 manifest) |
| `catalog/round17_western_thar_dualband_candidates.csv` | All 18 broad-scale Western Thar `WT1` pure-physics candidates (`0/18` survivors, + SHA-256 manifest) |
| `catalog/round16_r01_r18_full_audit.csv` | Full 5-gate physical falsification ledger for `R01`–`R18` (`0/18` survivors, + SHA-256 manifest) |
| `catalog/AUDIT_CERTIFICATE.md` | Reconciled cryptographic provenance & multi-round audit ledger (`310 passed / 310 collected`) |
| `catalog/AGENT_MEMORY.md` | Cross-round durable research memory synchronized to `v1.0.0` |
| `outputs/figures/` | 300-DPI PNG + SVG publication plates (`round15_fig1`, `round16_fig1`, `round17_fig1`, and prior live plates) |
| `outputs/chips/round17_western_thar/` | All 8 visually audited Round 17 six-panel Gate 4 chips (`state/round17_gate4_visual_review.jsonl`) |
| `state/memory/` | 4-tier persistent memory store (`generation = 4`, rules `R15M3`, `R16M1`, `R17M1`, `R17M2`) |
| `src/subterra_sar/` & `tests/` | Full multi-agent pipeline + **310 passing** offline regression & provenance tests |

---

## 6. Licenses

- **Source Code (`src/`, `tests/`, `tools/`):** MIT License.
- **Benchmark Catalogs, Audit Tables, Plates & Preprint (`catalog/`, `outputs/`, `release/v1.0.0/`, `paper/`):** CC-BY-4.0.
