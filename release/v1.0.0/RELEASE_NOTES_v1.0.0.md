# SubTerra-SAR `v1.0.0` (`SubTerra-SAR-Bench`) — Release Notes

- **Release Tag:** `v1.0.0`
- **Date (UTC):** `2026-12-19`
- **Status:** Publication-Ready Preprint & Benchmark Checkpoint (EarthArXiv / arXiv / Hugging Face / SCP Plaza Ready)
- **Repository:** `https://github.com/namandhakad712/Subterra-SAR`
- **Test Verification:** **310 passed, 4 skipped** (local gitignored OSM extract tests), **0 failed** (`outputs/pytest_report.txt`)

## Highlights of `v1.0.0`

1. **Publication-Ready 8-Page Rewritten Preprint (`paper/main.pdf`):**
   - Complete top-to-bottom scientific rewrite covering Rounds 6–17 with zero legacy Round-1 boilerplate or retired Nubra–Shyok references.
   - All 4 tables and 3 publication figures visually verified across all 8 rendered pages (zero clipped margins, zero undefined `\ref` or `??` warnings, 12 CrossRef-verified bibliography entries in `paper/references.bib`).

2. **Live Multi-Archive NISAR Dual-Band & Full `3×3` Quad-Pol (`QPDH`) Audit (Round 17):**
   - **Multi-archive census (`R17M2`):** Confirmed **26 NASA L-band (`20 DHDH`, `6 QPDH`) + 219 online ISRO Bhoonidhi S-band (`129 DHNA`, `90 CRNA`)** over the Western Thar Sand Sea, versus **0 online Bhoonidhi S-band (`HTTP 404`)** over Rub' al Khali (**183** L-band) and Sahara Wadi Howar (**66** L-band).
   - **Independent live verification of Round-14 reaches `R01`–`R09`:** **0/9** inside `[3.5, 9.5] dB` (`|L − S| = 1.010–2.223 dB`, in-band `0.000–0.025`), with full `QPDH` exposing dihedral double-bounce (`α = 74.8°–81.4°`) on Chandan–Lathi `R06/R07/R09`.
   - **Pure-physics, zero-ML, zero-DEM-input (`R15M3`) scan of Western Thar (`WT1`–`WT3`, `1,728 km²` / `349.20 km²` hyper-arid dry sand `NDVI_max_3yr <= 0.14`):** **0** narrow-scale candidates, **0/18** broad-scale survivors, **0/8** Gate 4 six-panel visual survivors, and scale-independent `|L − S| >= 3.5 dB` connected-component spans capped at **0.12–0.45 km** (vs. `2.0 km` gate).

3. **Frozen Live Catalog & Four Binding Guardrails:**
   - `catalog/verified_anomalies.geojson` strictly preserved at **6 Round-9 features** (`C049`, `C596`, `C1220`, `C1430`, `C1808`, `C2325`), all `depth_estimate_m: null`.
   - Four binding failure rules codified in `state/memory/3_failure_registry.yaml` and tested in CI: **`R15M3`** (DEM-to-Gate-2 modality firewall), **`R16M1`** (3-year multi-season `NDVI <= 0.14` pre-masking + 1 km Gate 2.5), **`R17M1`** (dry-sand background centering of `Δσ_sub`), and **`R17M2`** (multi-archive S-band coverage verification).

4. **`SubTerra-SAR-Bench` Package (`release/v1.0.0/`), Overhauled Showcase (`site/index.html`) & Round 18 Bootstrap:**
   - Added `release/v1.0.0/{dataset_meta.yaml, DATASET_CARD.md, RELEASE_NOTES_v1.0.0.md}` with live SHA-256 checksums for every benchmark artifact.
   - Completely overhauled `site/index.html` with a responsive light/dark scientific design system, interactive 5-tab evidence explorer, lightbox publication plate viewer, and 8-chip Gate 4 gallery.
   - Added `HANDOFF_ROUND18_NEW_SESSION.md` for seamless thin-sand (`< 2 m`) Sahara/Arabia L-band `QPDH` + InSAR coherence continuation.

## Quick Verification

```bash
git checkout v1.0.0
pip install -e ".[dev,geo,earthdata]"
python -m pytest -v   # expects: 310 passed, 4 skipped
```
