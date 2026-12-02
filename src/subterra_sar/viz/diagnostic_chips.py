"""Round 10 -- 6-panel diagnostic chips for a REAL multimodal Gate 4.

The round-9 Gate 4 ran a deterministic numeric surrogate because no VLM was
available. Round 10 runs on a workstation whose agent CAN see images, so the
falsifier's Gate 4 is upgraded to an actual visual review of a 6-panel chip:

  (a) Sentinel-2 RGB (true colour, BOA reflectance)
  (b) Sentinel-2 SWIR clay ratio  B11 / B12  (buried-channel moisture/clay)
  (c) Copernicus GLO-30 shaded relief (dune vs valley morphology)
  (d) S-band HH (dB)   -- surface scatter, shallow penetration
  (e) L-band HH (dB)   -- deeper penetration, the paleochannel carrier
  (f) delta_sigma_sub (dB) -- L minus S, the subsurface differential

Design contract (zero fabrication):
  * every panel records its own source + validity fraction;
  * a panel that cannot be filled is drawn as an explicit "UNAVAILABLE"
    placeholder and named in `panels_missing` -- NEVER filled with a fake
    field;
  * the chip carries the candidate geometry overlay and its id;
  * a sidecar manifest with SHA-256 is written for the image;
  * the visual verdict is recorded separately (state/gate4_visual_review.jsonl)
    with reviewer model, prompt hash and per-panel reasoning, so a human can
    always re-trace which reviewer ran.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

PANEL_ORDER = ("s2_rgb", "s2_swir_clay", "dem_relief",
               "s_hh_db", "l_hh_db", "delta_sigma_sub_db")

# gate-context key aliases (the live falsifier context calls the
# differential panel "delta_db"; the chip names it by what it is)
PANEL_SOURCE = {"delta_sigma_sub_db": "delta_db"}

# a panel with less than this share of finite pixels is drawn as
# UNAVAILABLE (an all-NaN optical panel is not evidence of bare sand)
MIN_PANEL_VALID = 0.5

PANEL_TITLES = {
    "s2_rgb": "(a) Sentinel-2 RGB",
    "s2_swir_clay": "(b) S2 SWIR clay B11/B12",
    "dem_relief": "(c) GLO-30 shaded relief",
    "s_hh_db": "(d) S-band HH (dB)",
    "l_hh_db": "(e) L-band HH (dB)",
    "delta_sigma_sub_db": "(f) delta_sigma_sub (dB)",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _crop(arr, r0, r1, c0, c1):
    return None if arr is None else np.asarray(arr)[r0:r1, c0:c1]


def _placeholder(ax, title, reason):
    ax.set_facecolor("#1b1b1b")
    ax.text(0.5, 0.5, f"{title}\nUNAVAILABLE\n{reason}", color="#dddddd",
            ha="center", va="center", fontsize=6, transform=ax.transAxes)
    ax.set_xticks([])
    ax.set_yticks([])


def build_panels(ctx, cand, pad_px=64):
    """Crop the 6 panels around the candidate. Missing arrays stay None.

    An explicit ``ctx["_crop_box"] = (r0, r1, c0, c1)`` wins over the
    skeleton-derived box: the caller uses it to fetch per-candidate optical
    panels at exactly the crop size, so panels and overlay stay aligned.
    """
    rows = np.asarray(cand.skel_rows)
    cols = np.asarray(cand.skel_cols)
    ref = None
    for key in ("l_hh_db", "s_hh_db", "delta_db", "ndvi", "swir_clay"):
        if ctx.get(key) is not None:
            ref = np.asarray(ctx[key])
            break
    if ref is None:
        raise ValueError("gate context carries no raster panel to anchor the chip")
    box = ctx.get("_crop_box")
    if box is not None:
        r0, r1, c0, c1 = (int(v) for v in box)
        r0, c0 = max(0, r0), max(0, c0)
        r1, c1 = min(ref.shape[0], r1), min(ref.shape[1], c1)
    else:
        r0 = max(0, int(rows.min()) - pad_px)
        r1 = min(ref.shape[0], int(rows.max()) + 1 + pad_px)
        c0 = max(0, int(cols.min()) - pad_px)
        c1 = min(ref.shape[1], int(cols.max()) + 1 + pad_px)

    panels, missing = {}, []
    ch, cw = r1 - r0, c1 - c0
    for key in PANEL_ORDER:
        arr = ctx.get(key)
        if arr is None:
            arr = ctx.get(PANEL_SOURCE.get(key, key))
        if arr is None:
            panels[key] = None
            missing.append(key)
            continue
        a = np.asarray(arr)
        # a panel delivered already cropped to this candidate (per-candidate
        # optical fetch) is used as-is instead of being re-cropped
        cropped = a if a.shape[:2] == (ch, cw) else _crop(a, r0, r1, c0, c1)
        panels[key] = cropped
        # A panel that is mostly no-data is NOT a usable panel (round-10
        # finding: an S2 tile that merely intersects the window yielded
        # ~all-NaN optical panels while telemetry still said OK).
        if cropped is None or cropped.size == 0 or not np.isfinite(cropped).any():
            missing.append(key)
        elif float(np.isfinite(cropped).mean()) < MIN_PANEL_VALID:
            missing.append(key)
    return panels, {"row0": r0, "row1": r1, "col0": c0, "col1": c1}, missing, \
        (r0, r1, c0, c1)


def render_six_panel_chip(ctx, cand, out_path, dpi=300, pixel_m=20.0):
    """Render the 6-panel chip. Returns metadata dict (never raises on a
    missing panel; raises only when no raster anchors the chip)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    panels, box, missing, _ = build_panels(ctx, cand)
    r0, r1, c0, c1 = box["row0"], box["row1"], box["col0"], box["col1"]
    # candidate polyline in chip pixel coordinates
    rr = np.asarray(cand.skel_rows) - r0
    cc = np.asarray(cand.skel_cols) - c0
    fig, axes = plt.subplots(2, 3, figsize=(13.0, 8.6), dpi=dpi,
                             constrained_layout=True)
    for ax, key in zip(axes.flat, PANEL_ORDER):
        img = None if key in missing else panels.get(key)
        title = PANEL_TITLES[key]
        if img is None:
            _placeholder(ax, title, "source not ingested / mostly no-data")
            continue
        img = np.asarray(img, dtype=float)
        if key == "s2_rgb":
            ax.imshow(np.clip(img, 0, 1))
        elif key == "s2_swir_clay":
            v0, v1 = np.nanpercentile(img, [2, 98])
            ax.imshow(img, cmap="YlOrBr", vmin=v0, vmax=v1)
        elif key == "dem_relief":
            ax.imshow(img, cmap="terrain")
        else:
            v = float(np.nanpercentile(np.abs(img), 98)) or 1.0
            ax.imshow(img, cmap="RdBu_r" if key.endswith("delta_sigma_sub_db")
                      else "gray", vmin=-v, vmax=v)
        # candidate overlay
        ax.plot(cc, rr, "-", color="#00ff88", lw=1.0, alpha=0.95)
        ax.set_title(f"{title}", fontsize=7)
        ax.set_xticks([])
        ax.set_yticks([])
        frac = float(np.isfinite(img).mean()) if np.ndim(img) else 1.0
        ax.text(0.01, 0.01, f"valid {frac:.0%}", transform=ax.transAxes,
                fontsize=5, color="#ffffff",
                bbox=dict(fc="black", alpha=0.45, pad=1.0))

    fig.suptitle(
        f"{getattr(cand, 'candidate_id', 'candidate')} | "
        f"L={getattr(cand, 'length_km', float('nan')):.2f} km | "
        f"SI={getattr(cand, 'sinuosity', float('nan')):.2f} | "
        f"dSigma={getattr(cand, 'mean_delta_db', float('nan')):+.2f} dB | "
        f"20 m/px | {ctx.get('granule_label', '')}",
        fontsize=8)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)

    meta = {
        "artifact": out_path.name,
        "path": str(out_path),
        "utc": utc_now(),
        "candidate_id": getattr(cand, "candidate_id", None),
        "layout": list(PANEL_ORDER),
        "panels_present": [k for k in PANEL_ORDER if k not in missing],
        "panels_missing": missing,
        "panel_sources": {k: ctx.get(f"{k}_source", "ingested")
                          for k in PANEL_ORDER},
        "crop_rows": [r0, r1], "crop_cols": [c0, c1],
        "pixel_m": pixel_m,
        "dpi": dpi,
        "sha256": _sha256(out_path),
        "synthetic": False,
    }
    out_path.with_suffix(out_path.suffix + ".manifest.json").write_text(
        json.dumps(meta, indent=1, sort_keys=True) + "\n")
    return meta


def record_visual_review(chip_meta, reviewer_model, verdict, reason,
                         panel_notes=None, log_path=None):
    """Append one real multimodal review record (provenance-locked).

    verdict: "accept" | "reject" | "abstain"
    The prompt hash binds the record to the review instructions actually used.
    """
    if verdict not in ("accept", "reject", "abstain"):
        raise ValueError(f"bad verdict: {verdict!r}")
    prompt = ("You are a skeptical SAR geoscientist. Inspect the 6-panel chip "
              f"({', '.join(PANEL_ORDER)}). Decide whether the overlaid "
              "candidate is a natural buried paleochannel or a man-made / "
              "dune / surface artefact. Reject canals, farm bunds, roads, "
              "fences and interdune corridors. Answer accept|reject|abstain "
              "with a one-line reason per panel.")
    rec = {
        "utc": utc_now(),
        "candidate_id": chip_meta.get("candidate_id"),
        "chip": chip_meta.get("artifact"),
        "chip_sha256": chip_meta.get("sha256"),
        "reviewer_model": reviewer_model,
        "review_mode": "MULTIMODAL_VISUAL_REVIEW",
        "prompt_template": prompt,
        "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
        "verdict": verdict,
        "reason": reason,
        "panel_notes": panel_notes or {},
        "panels_missing": chip_meta.get("panels_missing"),
    }
    if log_path is not None:
        p = Path(log_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
    return rec
