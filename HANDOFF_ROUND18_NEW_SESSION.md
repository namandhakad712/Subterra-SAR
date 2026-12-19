# SubTerra-SAR — Round 18 New-Session Bootstrap (`v1.0.0` Frozen Baseline)

> **Use this file to start a brand-new research session with zero context loss.**
> Everything up to Round 17 is frozen, audited, visually verified, and tagged as **`v1.0.0` (`SubTerra-SAR-Bench`)** on `https://github.com/namandhakad712/Subterra-SAR`.

---

## 1. Exact Repository Entry Points

| Purpose | Exact Path |
| --- | --- |
| **Canonical Preprint (8 pp., verified PDF)** | `paper/main.pdf` (`paper/main.tex`, `paper/references.bib`) |
| **Authoritative Provenance Ledger** | `catalog/AUDIT_CERTIFICATE.md` (`310 passed / 310 collected`, 4 local-OSM skipped) |
| **Frozen Verified Live Catalog (DO NOT MODIFY WITHOUT FULL 5-GATE + MC + VISUAL PROOF)** | `catalog/verified_anomalies.geojson` (**6 Round-9 features**: `C049`, `C596`, `C1220`, `C1430`, `C1808`, `C2325`; all `depth_estimate_m: null`) |
| **Round 17 Dual-Band & QPDH Audit Data** | `catalog/round17_r01_r09_live_dualband_audit.csv`, `catalog/round17_western_thar_dualband_candidates.csv`, `state/round17_dualband_record.json`, `state/round17_gate4_visual_review.jsonl` |
| **Round 16 Five-Gate Confounder Audit** | `catalog/round16_r01_r18_full_audit.csv`, `state/gate4_visual_review.jsonl` |
| **`SubTerra-SAR-Bench v1.0.0` Release Package** | `release/v1.0.0/dataset_meta.yaml`, `release/v1.0.0/DATASET_CARD.md`, `release/v1.0.0/RELEASE_NOTES_v1.0.0.md` |
| **4-Tier Persistent Memory Store** | `state/memory/{1_episodic_runs.sqlite, 2_semantic_knowledge.json, 3_failure_registry.yaml, 4_evolution_generation.json}` (`generation = 4`) |
| **Core Ingest, Coreg & Physics Modules** | `src/subterra_sar/ingest/{cmr_asf.py, bhoonidhi.py, coreg.py}`, `src/subterra_sar/physics/`, `src/subterra_sar/audit/truth_verifier.py` |
| **Regression Suite Entry Point** | `python -m pytest -v` (baseline: **310 passed, 4 skipped**; `outputs/pytest_report.txt`) |

---

## 2. Frozen Baseline Numbers (`v1.0.0`)

- **Verified Live Catalog:** `6` Round-9 features (`4/4` lower Wadi Howar positive control at `p = 9.99e-4`; `2` Kutch L-only surface geomorphic features `C049`/`C596` with live same-date `|L − S| ≈ 1.0 dB`), all `depth_estimate_m: null`.
- **Thar `R01`–`R18` Audit (Rounds 14–17):** `0/18` survived Gates 1–4 (`18 -> 12 OSM -> 10 GLO-30 -> 4 1km-GST -> 0 S2-3yr-NDVI -> 0 Gate-4 visual`). Live same-second `L − S` + `QPDH` on `R01`–`R09` confirmed `0/9` inside `[3.5, 9.5] dB` (`|L − S| = 1.010–2.223 dB`), with `QPDH` dihedral double-bounce `α = 74.8°–81.4°` on `R06/R07/R09`.
- **Western Thar Sand Sea (`WT1`–`WT3`, `1,728 km²` / `349.20 km²` dry sand):** `0` narrow-scale, `0/18` broad-scale, `0/8` Gate 4 visual survivors; max `|L − S| >= 3.5 dB` connected-component span **`0.12–0.45 km`** (vs. `2.0 km` gate). Active 10–30 m mega-draa dunes exceed L-band dry-sand imaging depth (~0.8–1.6 m).
- **Multi-Archive Census (`R17M2`):** Western Thar (`26` L-band / `219` Bhoonidhi S-band), Rub' al Khali (`183` L / `0` S), Sahara Wadi Howar (`66` L / `0` S).

---

## 3. Binding Failure Rules (Non-Negotiable for Round 18+)

1. **`R15M3` — Strict Modality Firewall:** NEVER pass DEM elevation, slope, or TPI into any radar detector or ML model whenever Gate 2 evaluates on Copernicus GLO-30 topography. (Gen-2 `7260013705553772545` was permanently retired at 857 candidates for violating this rule.)
2. **`R16M1` — Multi-Season Optical Pre-Masking & 1 km Flanking Gate 2.5:** Dry-season single-scene NDVI hides seasonal cropping (`0.06–0.14` dry vs. `0.19–0.77` 3-yr max). Pre-mask strictly with 2024–2026 Sentinel-2 L2A PB05 (`-0.1` offset) **`NDVI_max_3yr <= 0.14`** (strict hyper-arid) and live OSM 150 m exclusion; always run enhanced 1 km flanking GLO-30 GST & periodicity Gate 2.5.
3. **`R17M1` — Dry-Sand Background Centering of `Δσ_sub`:** Anchor any `L − S` radiometric offset strictly on unmasked dry sand (`NDVI_max_3yr <= 0.14` outside 150 m OSM), never whole-scene medians (which surrounding cropland biases by `-1.11` to `-1.82 dB`).
4. **`R17M2` — Multi-Archive S-Band Coverage Pre-Check:** ISRO Bhoonidhi currently holds **0 online S-band granules (`HTTP 404`)** over Rub' al Khali and Sahara Wadi Howar. Do NOT schedule simultaneous `L − S` runs outside India without first verifying live Bhoonidhi coverage.
5. **Positive-Control Gate & Zero-Abstention Visual Audit:** Any algorithmic change MUST retain `>= 4/4` lower Wadi Howar recall at `p < 0.001` before deployment, and every candidate promoted toward the catalog must pass 100% six-panel Gate 4 visual inspection with zero abstentions.

---

## 4. Verified Credential Expectations (Environment Variables Only — Never Commit)

| Service | Required Environment Variables | Expected Live Probe Behavior |
| --- | --- | --- |
| **NASA Earthdata (ASF NISAR L-band `NISAR_L2_GCOV_V1`)** | `SUBTERRA_EDL_TOKEN` (full ~700-char EDL Bearer JWT; `EARTHDATA_TOKEN` alias supported) | Direct CloudFront redirect `HTTP 303` on `nisar.asf.earthdatacloud.nasa.gov` byte-range HDF5 reads (do not use short 21-char API keys — they return `HTTP 401`) |
| **ISRO Bhoonidhi (NISAR S-band `NISAR_SSAR_GCOV`)** | `BHOO_USERNAME`, `BHOO_PASSWORD` | Authenticated session `HTTP 200` on `bhoonidhi-api.nrsc.gov.in`; clean session logout `HTTP 200` on exit |
| **Public Auxiliary APIs (No Key Required)** | None | Copernicus GLO-30 AWS COG, Element84 Earth Search Sentinel-2 L2A STAC, Overpass OpenStreetMap |

*Security invariant:* Load secrets via Workbench **Settings → Credentials** or shell env vars only. Never write tokens/passwords into `.env`, scripts, logs, CSVs, manifests, or git commits.

---

## 5. Round 18 Scientific Mission: Thin-Sand (`< 2 m`) Hyper-Arid Sahara & Arabian Targets

Because Western Thar mega-draa dunes (`10–30 m`) exceed L-band penetration depth and Bhoonidhi lacks S-band outside India, **Round 18 should target thin-sand (`< 2 m`), ultra-dry (`NDVI_max_3yr <= 0.10`) sand sheets using live NASA L-band full quad-pol (`QPDH`) Cloude–Pottier `H / α`, multi-orbit (ascending + descending) cross-persistence, and 12-day L-band interferometric coherence**:

| Priority | Target Region | Proposed Search BBox `[W, S, E, N]` | Live NASA L-Band Census (Round 17) | Geological Rationale |
| :---: | --- | --- | --- | --- |
| **P1** | **Eastern Sahara — Selima Sand Sheet & Wadi Howar Margins** (Sudan / S. Egypt) | `[26.00, 16.50, 30.50, 22.00]` | **66+ granules** (`DHDH`, `NASV`, `SHSH`; check new `QPDH` additions) | Field-verified `0.5–2.0 m` dry quartz sand sheet overlying SIR-A/B radar rivers (Schaber et al. 1986; McCauley et al. 1986); proven L-band penetration window |
| **P2** | **Western Rub' al Khali & Wadi ad-Dawasir Paleodrainage Apron** (Saudi Arabia / Oman) | `[48.00, 18.00, 56.00, 23.00]` | **183 granules** (`163 DHDH`, `20 SHSH`; check new `QPDH` additions) | Thin marginal sand sheets and interdune gravel flats flanking documented SIR-C/X-SAR paleodrainages (Dabbagh et al. 1997); avoid `> 20 m` central star-dune ergs |
| **P3** | **Kufrah Paleodrainage Basin** (SE Libya) | `[20.50, 21.50, 25.00, 26.00]` | Query live CMR `NISAR_L2_GCOV_V1` (prefer `QPDH` + 12-day repeats) | Documented ALOS/PALSAR buried mega-paleodrainage (Paillou et al. 2009, 2012) beneath thin dry sand cover |
| **P4** | **Thin-Sand (`< 2 m`) Dune-Free Thar Windows** (GPR-Anchored) | Local `<= 10×10 km` windows around verified GPR transects (e.g., Tanot–Kishangarh thin-sheet aprons) | **26 L + 219 S** already confirmed | Only Thar regime where simultaneous `L − S` (`[3.5, 9.5] dB`) can physically reach buried gravel beds without `10–30 m` mega-draa attenuation or cropland masking |

### Recommended Round 18 Execution Protocol (Zero ML First)
1. Run live NASA CMR census for `QPDH` + 12/24-day same-track L-band repeats over P1–P3.
2. Pre-mask strictly with 2024–2026 Sentinel-2 `NDVI_max_3yr <= 0.10`, dry-RGB exposed bedrock/playa exclusion, and live OSM 150 m exclusion.
3. Compute pure-physics L-band `QPDH` Cloude–Pottier `H / α` (requiring non-dihedral `α < 55°`), cross-orbit ascending/descending agreement (`r >= 0.50`), 12/24-day temporal persistence (`r >= 0.70`), and 1 km normal-profile prominence (`>= 2.5 dB`).
4. Enforce full Gates 1, 2 (evaluator-only GLO-30), enhanced 2.5 (1 km flanking GST), 3 (optical invisibility), Monte Carlo `N = 1,000` (`p < 0.001`), and 100% six-panel Gate 4 visual inspection before proposing any new catalog entry.
