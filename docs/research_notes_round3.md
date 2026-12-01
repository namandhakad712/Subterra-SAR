# Research notes — round 3 (Task 3-c, 2026-11-29, Agent-0 live round)

Method: web-search verification round; every claim below carries a source
URL that was actually returned/opened during the search. UNVERIFIED items
are labelled as such. These notes feed the next live round.

## 1. NISAR S-band availability — the big unlock

**Finding: NISAR S-band L2 GCOV products ARE released — via ISRO's
Bhoonidhi portal, not via ASF/NASA.** This explains our 2026-11-29 census
result (S-band grids ABSENT from all 11/11 matched Thar granules at ASF):
the ASF-hosted `NISAR_L2_GCOV_V1` collection is L-band only; S-band lives
at Bhoonidhi.

- ISRO release note (Cycle 25 onward, commenced 2026-07-08; "all acquired
  S-Band SAR products" onward-processed; includes S-band GCOV sample
  granules named `NISAR_S2_PR_GCOV_025_*_DHNA_*` — e.g. an Idaho HH+HV FCC
  from 2026-07-09):
  https://www.isro.gov.in/NISARS_Band_SAR_Data_Products_Release.html
- Bhoonidhi S-SAR daily processed products page (radiometric, geometric
  and polarimetric calibration applied):
  https://bhoonidhi.nrsc.gov.in/NISAR/NisarProducts.html
- ASF NISAR availability overview ("NISAR L-band products are now available
  to the public. In addition, NISAR S-band products can be accessed through
  ISRO's Bhoonidhi data hub"):
  https://nisar-docs.asf.alaska.edu/availability-overview
- ASF products overview (validated L-band GCOV products for all
  acquisitions starting 2026-10-21):
  https://nisar-docs.asf.alaska.edu/products-overview
- NISAR Data Product Format Document v1.2.1 (L&S band Level-1/2 HDF5
  format — shared with Bhoonidhi S-band products):
  https://bhoonidhi.nrsc.gov.in/NISAR/NISAR_Data_Product_Format_Document_V1.2.1_digisigned.pdf

**Action:** the full blueprint L/S cross-frequency decomposition
(delta_sigma_sub = L-HH − S-HH) is achievable NOW with a free Bhoonidhi
account + S-band GCOV over the AOI. This was already listed as the mission
"Bhoonidhi S-band access not configured" blocker.

## 2. Paleochannel vs interdune discrimination (Thar/Jaisalmer)

- Monika, Govil & Thakur (2022), "Contribution of L band SAR data for
  identification of buried/paleochannels in Jaisalmer region of
  Rajasthan, India", Adv. Space Research 70(12):3870-3877, DOI
  10.1016/j.asr.2022.03.036 — the exact predecessor study for our AOI:
  L-band + ground-penetrating radar integration for buried channel
  detection in Jaisalmer. CORRECTION (round 6, subagent 6-b, Crossref/
  OpenAlex/SemanticScholar-verified): the earlier attribution "Govil &
  Mishra (2022)" was WRONG — the authors are Monika (single-name first
  author), Himanshu Govil, Mahesh Thakur; no Mishra exists on the paper,
  and the volume/pages are 70(12):3870-3877 (not 70:3870). Full text is
  closed access; quantitative dB contrasts remain [UNVERIFIED]; the
  companion abstract (Bhaumik, Govil, Besoya & Thakur, ICPC2T 2025, DOI
  10.1109/icpc2t63847.2025.10958618) confirms ALOS PALSAR-2 L-band data
  over the same area, buried channels "20 km northeast of Jaisalmer",
  validated by field investigation + GPR survey (GPR showed buried
  fluvial deposits causing high-amplitude reflections).
  https://ui.adsabs.harvard.edu/abs/2022AdSpR..70.3870M/abstract
  (ScienceDirect PII S0273117722002447; ResearchGate mirror:
  https://www.researchgate.net/publication/359774609)
- NRSC "River Saraswati" integrated report (2014) — Ghaggar-Hakra
  palaeochannel course mapping from remote sensing + GIS + ground data;
  the canonical course maps for planning subwindow placement:
  https://bhuvan-app1.nrsc.gov.in/saraswati/usertasks/saraswati/docs/Report_Saraswati_Integrated_Nov.2014.pdf
- Durcan et al. (2017), "Holocene landscape dynamics in the Ghaggar-Hakra
  palaeochannel region at the northern edge of the Thar Desert" —
  geomorphology/OSL context including the Jaisalmer region:
  https://ora.ox.ac.uk/objects/uuid:6666605c-da21-4ddf-b871-f89847b26c72
- Mehdi et al. (2016), palaeochannel configuration in the Saraswati basin
  (Haryana/Rajasthan) via digital remote sensing + GIS:
  https://www.episodes.org/journal/view.html?doi=10.18814/epiiugs/2016/v39i1/89234
- Blumberg et al. (1993), radar imaging of aeolian dune fields — dunes
  appear as dark/bright LINEAR features (the core false-positive
  mechanism our Gate 2/4 must handle):
  https://ntrs.nasa.gov/api/citations/19950017521/downloads/19950017521.pdf

**UNVERIFIED** (search snippets only, not opened): specific published
width/sinuosity statistics for Ghaggar-Hakra tributary channels near
Jaisalmer; the exact latitude band where the mapped course crosses our
70.35-71.15E, 26.65-27.35N AOI. Next round: open the NRSC report PDF and
extract the course coordinates before choosing additional subwindows.

## 3. Cross-frequency / penetration methods

- MDPI Remote Sensing (2026), "Penetration Depth Investigation of L-Band
  and S-Band SAR Signals into Soils and Hard Ground Surfaces" — L-band
  penetration in dry sand confirmed; basis for the L/S differential:
  https://www.mdpi.com/2072-4292/18/15/2566
- IAS (L-band SAR subsurface archaeology overview — penetration of several
  metres into dry aeolian sands):
  https://iasarabia.org/research/using-l-band-synthetic-aperture-radar-to-detect-subsurface-archaeological-remains

## 4. Ranked recommendations for the next live round

1. **Enable Bhoonidhi S-band access** (free registration) and ingest
   `NISAR_S2_*_GCOV` over the Thar AOI -> run the full blueprint
   L/S `delta_sigma_sub` decomposition (removes the L-only surrogate
   limitation AND re-enables burial-depth inversion).
2. **Subwindow placement along the mapped paleochannel course**: open the
   NRSC Saraswati report, extract the mapped Ghaggar-Hakra course
   coordinates, and position the next 50x50 km subwindows ON the mapped
   course instead of the AOI bbox centre (our pass-1/2 subwindow was
   centred at 70.75E, 27.0N without course information).
3. **Interdune-confounder gate**: our VLM review flagged that dark NE-SW
   interdune corridors are sub-parallel to any paleochannel; add a
   morphometric gate comparing candidate azimuth against the DUNE-crest
   azimuth field (Blumberg 1993 basis; our dune_crest_azimuth input is
   currently UNAVAILABLE — a dune-crest extraction from the DEM would
   close this gap).
4. Read Monika, Govil & Thakur 2022 (DOI 10.1016/j.asr.2022.03.036,
   closed access — institutional Elsevier access or the 2025 ICPC2T
   companion paper) in full and calibrate our contrast thresholds to
   their reported Jaisalmer paleochannel backscatter contrasts.
