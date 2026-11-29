# Gate-4-style VLM adversarial review (LIVE plate) — REAL model execution

- Reviewed artifact: outputs/figures/thar_jaisalmer_core_live_plate_300dpi.png
  (inspected as 900-px JPEG thumbnail, sha256 42d33ff9adf47e63)
- Executed: 2026-11-29T16:08:16Z via the z-ai VLM backend (vision chat), by Agent-0.
- Context given to the reviewer: 4-panel plate from Project SubTerra-SAR,
  REAL NISAR L-band L2 GCOV over the Thar Desert; panels (a) L-HH dB,
  (b) D_vol, (c) dark-contrast surrogate, (d) L-only score.
- Agent-0 correction for the record: the review states "only one acquisition
  date" — in fact the ingest ALSO read a real second granule
  (NISAR_L2_PR_GCOV_036_063_D_075_4005_DHDH_A_20261121T135703) for the
  temporal-persistence machinery; zero candidates survived the pre-filters,
  so the temporal test had no candidate to execute on. No cyan "verified"
  network exists in this plate (0 verified); the lines visible are
  gate-rejected/white prefilter-stage geometry only.

## Verbatim VLM response

**1) Real SAR appearance — yes.**
Panel (a) shows the hallmarks of genuine L-band GCOV over the Thar: strong multiplicative speckle, elongated bright/dark streaks aligned with the longitudinal dune ridges (NE–SW orientation in the west/center), a large bright aeolian sand sheet/interdune complex in the east and southeast, scattered very bright point targets (consistent with settlements/rock outcrops near Jaisalmer), and shadowing on dune flanks. The dune-corridor morphology is coherent and anisotropic — not synthetic noise.

**2) Artifacts — minor, nothing disqualifying.**
- No obvious swath seam or major blocky compression mosaicking visible across the 50 km tile.
- Slight faint striping/streaking in (a) along-track direction, but this tracks dune orientation — more likely real texture than a sensor artifact; worth a quick look at incidence-angle profiles to confirm.
- (b), (c), (d) appear well co-registered to (a): bright dune streaks and dark interdune patches align panel-to-panel; the point scatterers in (a) sit within the corresponding high-D_vol / high-score spots in (b)/(d). No visible offset at 2 km scale inspection.
- The bottom white margin in (a) is just data dropout/no-data at tile edge — cosmetic.
- Note: (d) colorbar clipped at p99.9 — fine, but means saturated hotspots (e.g., the bright cluster at ~E42–46, N12–18, likely urban/rock) are amplitude artifacts, not hydrology.

**3) Linear/curvilinear dark features — yes, in panel (c) primarily.**
Panel (c) shows several broad, coherent NE–SW dark curvilinear corridors (e.g., through the center and eastern half) that correspond to low-backscatter interdune/sand-sheet tracts, which is exactly what a dark-contrast surrogate should highlight. They are semi-continuous and sub-parallel to the dune field, so a genuine buried-channel interpretation is *possible* but confounded by interdune morphology. Panel (d)'s gated "verified live" network (cyan) follows some of these corridors but is sparse; the magenta/gate-rejected candidates are mostly short, anisotropic dune streaks — correctly rejected, in my view.

**4) Verdict: OK with concerns.**
- Data quality is good enough to run the pipeline: real speckle/statistics, no registration or swath artifacts, sensible dB and D_vol ranges (D_vol ~0.2–0.35 typical of sparse vegetation over sand).
- Concerns: (i) dark corridors in (c) are heavily entangled with interdune topography — need morphometric gating independent of darkness; (ii) only one acquisition date (2026-10-28), so the "MC + temporal" gate in (d) is effectively unsupported; (iii) S-band grids absent from the granule, so the "dual-core" claim is L-only — any dual-frequency cross-checks are currently fictional; (iv) hotspot in (d) SE quadrant looks like a settlement artifact, ensure urban masking.
Proceed, but treat the extracted network as candidate, not confirmed, until multi-temporal and morphology checks pass.

## Provenance

- Raw response JSON: /tmp/vlm_plate_review.json (ephemeral); response sha256
  6b3b4e561d774f2d
- The automated in-pipeline Gate 4 remains the deterministic surrogate
  (no VLM API key in the pipeline env); this review is an orchestration-level
  (Agent-0) multimodal check recorded alongside it.
