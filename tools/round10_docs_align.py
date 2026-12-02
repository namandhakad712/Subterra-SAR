"""Round-10c docs correction -- align README/site/paper with the audited record.

Fixes the overstatements found by the independent verification pass:
  * "reviewed 2 and abstained on 9 of the 11 reviewed" -> 2 INSPECTED (both
    rejected), 9 ABSTAINED (not inspected);
  * Sahara "0/0 coverage" -> Bhoonidhi NO RESULTS FOUND + control-bbox evidence;
  * Kutch depth: state that the formula gives 0.19 m but it is flagged
    outside the penetration band, so the catalog depth stays null;
  * imaging depth 0.8-2.5 m -> ~0.8-1.6 m (0.25-0.5 skin depth; ~1.5 m);
  * test count -> 182.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

README = [
    ("> persistence), and the real 6-panel multimodal Gate-4 review **rejected 2\n"
     "> and abstained on 9** of the 11 reviewed candidates as\n"
     "> interdune-corridor / Δσ-gradient artifacts.",
     "> persistence), and the 6-panel multimodal Gate-4 review **inspected 2 of\n"
     "> the 11 chips (both rejected)** as interdune-corridor / Δσ-gradient\n"
     "> artifacts, while the other 9 are explicit **abstentions — not passes**."),
    ("> same-frame, same-date coverage for the verified L pair, while **Wadi\n"
     "> Howar returned 0/0 S-band coverage**, so its depth stays `null`; the\n"
     "> Kutch depth inversion was **executed** (same-date S-band DHNA granule\n"
     "> 034_041_A_014, 2026-10-27) and returned an honest **negative**: the L-S\n"
     "> differential at C049/C596 is only ~1.0 dB with 3.6-4.8 % of pixels inside\n"
     "> the 3.5-9.5 dB penetration band, so the inversion does **not** corroborate\n"
     "> the L-only verification and no depth is published\n"
     "> (`state/depth_inversion_round10_kutch.json`).",
     "> same-frame, same-date coverage for the verified L pair. **Wadi Howar:\n"
     "> Bhoonidhi answers the search with its documented NO RESULTS FOUND\n"
     "> response (HTTP 404) while control bboxes return granules in the same\n"
     "> session** — so no S-band coverage there and its depth stays `null`. The\n"
     "> Kutch inversion was **executed** (S-band DHNA granule 034_041_A_014,\n"
     "> 2026-10-27) and returned an honest **negative**: the L-S differential at\n"
     "> C049/C596 is only ~1.0 dB with 3.6-4.8 % of pixels inside the 3.5-9.5 dB\n"
     "> penetration band. The formula would give 0.19 m, but that value is\n"
     "> flagged `DIFFERENTIAL_OUTSIDE_PENETRATION_BAND`, so the catalog depth\n"
     "> stays `null` and 0.19 m is not a burial estimate\n"
     "> (`state/depth_inversion_round10_kutch.json`)."),
    ("181 collected /\n> 181 passed", "182 collected /\n> 182 passed"),
    ("181 collected / 181 passed", "182 collected / 182 passed"),
]

SITE = [
    ("rejected 2 and abstained on 9 of the 11 reviewed candidates as\n"
     "    interdune-corridor / Δσ-gradient artifacts",
     "inspected 2 of the 11 chips (<b>both rejected</b>) as interdune-corridor /\n"
     "    Δσ-gradient artifacts; the other 9 are explicit abstentions, not passes"),
    ("Wadi Howar positive control: <b>0/0</b> S-band coverage in Sep–Dec 2026,\n"
     "    so its verified features keep <code>depth_estimate_m = null</code> —\n"
     "    recorded, not fabricated.",
     "Wadi Howar positive control: Bhoonidhi returns its documented <b>NO RESULTS\n"
     "    FOUND</b> (HTTP 404) for that AOI while control bboxes return granules\n"
     "    in the same session — <b>no S-band coverage</b>, so its four features\n"
     "    keep <code>depth_estimate_m = null</code>. The formula would give\n"
     "    0.19&nbsp;m for the Kutch features but the differential is outside the\n"
     "    penetration band, so no depth is published."),
    ("181 collected / 181 passed", "182 collected / 182 passed"),
]

PAPER = [
    ("rejected 2 and abstained on 9 of the 11 reviewed candidates as\n"
     "interdune-corridor / $\\Delta\\sigma$-gradient artifacts.",
     "inspected 2 of the 11 chips and rejected both as interdune-corridor /\n"
     "$\\Delta\\sigma$-gradient artifacts; the remaining 9 are explicit\n"
     "abstentions, not passes."),
    ("$\\approx\\SI{1.0}{dB}$ with 3.6--4.8\\,\\% of pixels inside\n"
     "the 3.5--9.5\\,dB penetration band, so the inversion does not corroborate the\n"
     "L-only verification and no burial depth is published;",
     "$\\approx\\SI{1.0}{dB}$ with 3.6--4.8\\,\\% of pixels inside\n"
     "the 3.5--9.5\\,dB penetration band. The formula would return 0.19~m, but that\n"
     "value is outside the physically credible penetration range and is therefore\n"
     "withheld rather than published as a depth;"),
    ("the four Wadi Howar\npositive-control features have no S-band coverage at all (0/0 granules).",
     "the four Wadi Howar\npositive-control features have no S-band coverage (Bhoonidhi NO RESULTS FOUND\n"
     "for that AOI, while control bboxes return granules in the same session)."),
    ("181 collected / 181 passed", "182 collected / 182 passed"),
]


def patch(rel, pairs):
    f = ROOT / rel
    t = f.read_text(encoding="utf-8")
    for old, new in pairs:
        if old in t:
            t = t.replace(old, new)
            print(f"  ok {rel}: {old[:45]!r}")
        elif new in t:
            print(f"  already {rel}: {old[:45]!r}")
        else:
            print(f"  MISS {rel}: {old[:45]!r}")
    f.write_text(t, encoding="utf-8")


# Round-10d: the Gate-4 review was completed to full coverage -- all 8 chips
# were individually inspected with six panels each and ALL 8 were rejected
# (the earlier "2 inspected / 6 abstained" text is superseded).
FINAL = {
    "README.md": [
        ("> persistence), and the 6-panel multimodal Gate-4 review **inspected 2 of\n"
         "> the 8 chips (both rejected)** as interdune-corridor / Δσ-gradient\n"
         "> artifacts, while the other 6 are explicit **abstentions — not passes**.",
         "> persistence), and the 6-panel multimodal Gate-4 review **inspected all 8\n"
         "> chips and rejected every one** as interdune-corridor / Δσ-gradient\n"
         "> artifacts — no candidate survives, and no abstention is counted as a pass."),
    ],
    "site/index.html": [
        ("<b>2 of the 8 chips were individually\n"
         "    inspected and both were rejected</b> as interdune-corridor / Δσ-gradient\n"
         "    artifacts; the remaining <b>6 are explicit abstentions, not passes</b>.",
         "<b>All 8 of the 8 chips were individually\n"
         "    inspected and every one was rejected</b> as interdune-corridor / Δσ-gradient\n"
         "    artifacts — no candidate survives, and no abstention is counted as a pass."),
    ],
    "paper/main.tex": [
        ("inspected 2 of the 8 chips and rejected both as interdune-corridor /\n"
         "$\\Delta\\sigma$-gradient artifacts; the remaining 6 are explicit\n"
         "abstentions, not passes.",
         "inspected all 8 chips and rejected every one as interdune-corridor /\n"
         "$\\Delta\\sigma$-gradient artifacts; no candidate survives the review, and no\n"
         "abstention is counted as a pass."),
        ("single-date and both visually inspected candidates were rejected, no candidate",
         "single-date and all eight visually inspected candidates were rejected, no candidate"),
    ],
}


def main():
    patch("README.md", README)
    patch("site/index.html", SITE)
    patch("paper/main.tex", PAPER)
    print("round-10d (Gate-4 full coverage):")
    for rel, pairs in FINAL.items():
        patch(rel, pairs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
