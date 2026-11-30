# Mapped Saraswati paleo-valley course vs our AOI + interdune-confounder gate design

Round 6 research record (Subagents 6-c + follow-up, 2026-11-30). Method:
web-source verification; every fact below was actually read at its source
URL; interpretations and interpolations are labelled; unverified items are
marked [UNVERIFIED]. Primary source: A. Kar (2020), "The Thar Desert of
India: Aeolian-dominated landscape", Proc. Indian Natl. Sci. Acad. 86:405-417
(full text read): http://insa.nic.in/writereaddata/UpLoadedFiles/PINSA/PINSA_2020_Art3.pdf

## 1. Mapped course (Kar 2020, after Ghose et al. 1979; Kar 1987)

Kar maps the buried Saraswati paleo-valley "through Anupgarh, Khajuwala,
Tanot, Shahgarh and further south to Umarkot", with the "Umarkot-Shahgarh
tract" downstream (silt-dominated, less dune-forming sand) and the
"stream more sand-dominated in its upstream reaches (Anupgarh area)".
Kar also documents that the buried valley "still tends to control through
micro-topographic variation the wind flow pattern, which in turn makes
subtle variations in dune shape and orientation along the valley's obscure
margins", with sinuous source-bordering dunes ("Naiwals") along abandoned
courses. A separate buried reach (north-central desert, under thick
aeolian sand) passes Rawatsar, Pallu, Dungargarh.

Waypoints (coordinates via Wikipedia/Open-Meteo gazetteer lookup; Kar 2020
gives NO coordinates, only place names + qualitative directions):

| Place | approx lon, lat | Coordinate source |
|---|---|---|
| Anupgarh | 73.21E, 29.19N | Wikipedia lookup |
| Khajuwala | 72.59E, 28.70N | Wikipedia lookup |
| Tanot | 70.354E, 27.798N | Wikipedia lookup (Tanot Mata Temple) |
| Shahgarh | ~69.90E, 27.12N | GeoNames lookup — FLAG: multiple Shahgarhs
  exist (incl. Cholistan 70.44E, 28.44N, contradicting Kar's "further
  south" ordering); which exact Shahgarh Kar means is [UNVERIFIED] |
| Umarkot/Umerkot | 69.74E, 25.36N | Wikipedia lookup |

## 2. Does the course cross our AOI [70.35-71.15E, 26.65-27.35N]?

**No — it skirts it** (waypoint-polyline interpolation, [interp]). Tanot
(70.354E, 27.80N) sits ~50 km NORTH of our NW corner, almost exactly on
the AOI's western meridian; south of Tanot the course bends S-SSW toward
Shahgarh (~69.9E, 27.1N) and Umerkot, staying ~25-45 km WEST of the AOI's
70.35E boundary. Caveats: (i) Kar's Fig. 1 red-line geometry is not
extracted from the scanned figure — [UNVERIFIED]; (ii) Fig. 1 shows
multiple palaeochannel lines; other unnamed lines may cross the AOI —
[UNVERIFIED].

**Consequence for the mission:** the pass-1/pass-2 Thar subwindow
(50x50 km at the AOI centre, 70.75E 27.0N) was placed WITHOUT course
knowledge and sits ~25-45 km east of the mapped course. The round-6
course-informed subwindow (configs/targets.yaml `subwindow_center:
[70.30, 27.20]`) sits on the Tanot-Shahgarh reach at its closest
approach to the AOI. This is now the primary placement; the empirical
frame-coverage selection (164_D_075 frame) followed it automatically.

## 3. Recommended subwindows (50x50 km)

- PRIMARY: centre (70.30E, 27.20N) -> ~70.05-70.55E, 26.98-27.43N.
  Captures the Tanot-Shahgarh reach at its closest approach AND overlaps
  the AOI's NW strip, including the transverse/linear dune-field
  transition Kar describes for the Tanot-Anupgarh sector. (APPLIED.)
- BACKUP: centre (70.35E, 26.95N) -> ~70.10-70.60E, 26.73-27.18N. Hedge
  against the Shahgarh ambiguity (if the true reach lies nearer
  70.3-70.4E than the 69.9E GeoNames point).
- Verify both against Kar's Fig. 1 red lines / Ghose et al. (1979) map
  before locking further placements.

## 4. Dune-field facts (Kar 2020 + Ewing et al. 2006 orientation framework)

- The mapped AOI mixes NE-SW linear dunes (strong unimodal SW wind)
  with NW-SE closely-spaced transverse dune chains near Tanot ("Tanot-
  Anupgarh sector", Kar 2020) — i.e. the AOI is a MULTI-PHASE dune
  field; local crest-orientation spread can exceed 10 deg.
- Dune heights/wavelengths near the AOI: no readable numeric source
  found; [UNVERIFIED from memory] western Thar dunes ~15-40 m high,
  wavelengths ~0.5-2 km, taller megabarchans in the west.
- Ewing, Kocurek & Lake (2006, ESPL, doi:10.1002/esp.1312): compound/
  complex dune fields yield MULTIPLE crest-orientation populations —
  azimuth statistics alone cannot assume a single mode.

## 5. Gate 2.5 design — dune-crest azimuth alignment (interdune confounder)

The Gate-4-style VLM review of the real plate (state/gate4_vlm_live_review.md)
flagged the core false-positive mechanism: dark NE-SW interdune corridors
that mimic buried channels. Design (Subagent 6-c, sources: Wikipedia
structure tensor page, Ewing et al. 2006, Scuderi 2019 doi:10.1016/j.aeolia.2019.04.001):

(a) DEM pre-processing: fetch the four Copernicus GLO-30 tiles
    (N26/27E070/071, s3://copernicus-dem-30m, no-sign-request); reproject
    to UTM 42N @ 30 m; Gaussian smooth sigma~45 m (DSM shrub speckle);
    detrend (subtract sigma~15-20 km regional surface); mask settlements/
    irrigated IGNP command land (shelterbelt lineations); flag voids.
(b) Orientation field: gradient structure tensor (GST) with local scale
    sigma_g~45 m and integration windows s in {500, 1000, 2000, 4000} m;
    per pixel take the scale of maximum coherence; crest azimuth =
    eigenvector of the smaller eigenvalue +90 deg; keep azimuth,
    coherence c=((l1-l2)/(l1+l2))^2 and relief; valid where c>=0.15 and
    relief>=~5-10 m. Windowed 512-px FFT tiles give dominant dune
    wavelength (0.5-5 km band) + bimodality check. The complex
    double-angle form (kappa20=(l1-l2)e^{i2phi}) handles the 180 deg
    axial ambiguity natively.
(c) Statistic: resample candidate skeleton to 100 m stations; local
    fit azimuth over +-150 m; sample the crest-azimuth median in a 300 m
    buffer; per-station axial difference Delta in [0, 90] deg; report
    coherence-and-relief-weighted mean Delta, aligned-length fraction
    f10 (Delta<=10 deg) and f15, plus axial concentration. For bimodal
    tiles evaluate both modes and use the smaller Delta.
(d) Reject rule (scored, not naked-binary):
      REJECT as interdune  if mean Delta <= 10 deg AND f15 >= 0.70 AND
                           aligned length >= 1.5 x dune wavelength;
      SOFT-FLAG           if 10 < mean Delta <= 25 deg — then require the
                           crest-crossing discriminator (interdunes never
                           cross crest lines; a candidate crossing >30% of
                           skeletonized crests is safer) + periodicity check
                           (interdunes recur at ~wavelength/2 spacing);
      PASS/ABSTAIN        if mean Delta > 25 deg or valid dune coverage
                           < 60% of the buffered skeleton.
    Rationale: Kar 2020 documents dune realignment along the buried
    valley margins, so azimuth alone must never hard-reject a true
    channel — hence the soft band + crest-crossing corroboration.
(e) Cost: one-off AOI build ~7 M px @ 30 m: GST at 4 scales < 10 s CPU,
    ~250 MB RAM (tile-streamable); per candidate: O(stations) buffer
    lookups, milliseconds.

Expected separation in our AOI: dune crests/interdunes dominantly NE-SW
axial (with NW-SE transverse chains near Tanot); the mapped paleo-valley
runs N-S/NNE-SSW — typical channel-vs-crest Delta ~20-45 deg, whereas
interdune corridors sit at Delta~0-10 deg by construction.

## 6. Sources actually opened (this record)

- http://insa.nic.in/writereaddata/UpLoadedFiles/PINSA/PINSA_2020_Art3.pdf (Kar 2020, full text)
- https://www.nature.com/articles/s41598-017-05745-8 (Khonde et al. 2017)
- https://en.wikipedia.org/wiki/Thar_Desert ; /Dune ; /Structure_tensor
- https://registry.opendata.aws/copernicus-dem/
- Crossref/SemanticScholar/Unpaywall for: 10.1002/esp.1312,
  10.1016/j.aeolia.2019.04.001, 10.1130/g35657.1, 10.1016/j.geomorph.2007.10.016,
  10.16943/ptinsa/2020/49778, 10.1016/j.rsase.2025.101559
- Gazetteer lookups: Wikipedia coordinates API; Open-Meteo geocoding API
