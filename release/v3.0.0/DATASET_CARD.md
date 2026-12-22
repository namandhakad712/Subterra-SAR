# SubTerra-SAR-Bench (`v3.0.0`) — Dataset Card

- **Benchmark Name:** `SubTerra-SAR-Bench` (`v3.0.0`, superseding `v2.0.0` and `v1.0.0`)
- **EarthArXiv Preprint DOI:** [`10.31223/X5KV6K`](https://doi.org/10.31223/X5KV6K) (Version 2)
- **Author:** Naman Dhakad (`Independent Researcher, Madhya Pradesh, India`, `thisisnaman@duck.com`, ORCID `0009-0006-8490-6169`)
- **Release Date (UTC):** `2026-12-21`
- **Repository:** `https://github.com/namandhakad712/Subterra-SAR`
- **Interactive Monograph & 164-Proof Gallery:** `https://namandhakad712.github.io/Subterra-SAR/`
- **Licenses:** Dataset, catalogs, audit ledgers & plates **CC-BY-4.0**; Source code & tests **MIT**
- **Verification Suite:** **360 passed**, `4` local-OSM skipped (`0` failed; `outputs/pytest_report.txt`)

## 1. Benchmark Partitions

1. **Cumulative Verified Buried Paleochannels (Rounds 18–20b — `22` reaches, `73.814 km`):**
   - `catalog/round18_verified_paleochannels.geojson` (`9` reaches, `28.634 km`: `S2-C863` + `8 A3` Oman reaches).
   - `catalog/round20_oman_nejd_watershed.geojson` (`16` verified Oman reaches = `48.879 km` across `7` tiles = `17,133.54 km²`, including `8 A3`, `2 A3E`, `6 A3NE`, uniform GLO-30 D8 properties, `3` `INFERRED_GLO30_MACRO_HYDRAULIC_CONNECTOR` polylines, and `7` `SURVEY_TILE_FOOTPRINT` polygons).
   - `catalog/round20_selima_s5_nasv_verified.geojson` (`5` Northern Selima `5 MHz Mode 0005 NASV` reaches = `21.671 km`, including the `12.880 km` `C410+C369` trunk).
   - All `22/22` carry `depth_estimate_m: null` (`R17M2`), `0.00%` Geofabrik OSM PBF overlap (`150 m` & `100 m`), `100%` Gate 4 six-panel visual verification (`79/79` chips across Rounds 18–20, zero abstentions), and **11-year ALOS-2 PALSAR-2 vs. 2026 NISAR confirmation** (`r_all = 0.9324–0.9808`, median `0.9610`; `r_nz = 0.9401–0.9821`, median `0.9646`; `r_nz > r_all` on `22/22`).
2. **Official NISAR HDF5 NESZ Scaling Benchmark (`R20M1`):**
   - `catalog/round20_nasv_vs_2005_nesz_benchmark.csv` (`11` rows across `S5` Northern Selima and `K1` Kufrah): official `noiseEquivalentBackscatter` `-21.858 dB` (`20 MHz Mode 2005 DHDH`, `0` verified) vs. `-30.559 / -33.732 dB` (`5 MHz Mode 0005 NASV`, `SNR = +3.91 / +6.22 dB`, Deming slope `0.769`, `r = 0.9437`, unlocks `5` reaches = `21.671 km`; `K1` cross-basin control `r = 0.9242`, `0/13` honest zero).
3. **Multi-Epoch Post-Cyclone Hydro-Radar Time Series (`R20M2`):**
   - `catalog/round20_cyclone_hydro_radar_timeseries.csv` (`136` reach-epochs across `2015–2026`: `120 VALID`, `16` Oman 2016 `JAXA_MOSAIC_GAP`), proving `-2.79 to -3.84 dB` HH / `-2.86 to -3.72 dB` HV post-cyclone interfluve attenuation (`2019–2021`), stable channel cores (`<= 0.59 dB`), `0.0°` `linci` drift, invariant Selima control (`< 0.36 dB`), and explicit pre-ARB01 `2020-01-15` chronology.
4. **Archival `v1.0.0` & `v2.0.0` Falsification Lineage:**
   - `catalog/verified_anomalies.geojson` (`6` legacy Round-9 features with `R18M2` modern Nile floodplain erratum on `C1220/C1430/C1808/C2325` + `2` Kutch L-only surface geomorphic reaches `C049/C596`), Round 16 Thar `R01–R18` (`0/18` five-gate survivors), Round 17 live `L − S` + `QPDH` (`0/9` in-band, `349.20 km²` Western Thar honest zero, `219` Bhoonidhi S-band vs. `0` Sahara/Arabia).

## 2. Binding Rules & Quality Controls

Enforced across `state/memory/3_failure_registry.yaml` (`generation: 6`): `R11M4`, `R15M3`, `R16M1`, `R17M1`, `R17M2`, `R18M1`, `R18M2`, `R20M1`, `R20M2`. Complete SHA-256 checksums for every v3.0.0 artifact live in `release/v3.0.0/dataset_meta.yaml`.
