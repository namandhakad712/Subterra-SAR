#!/usr/bin/env python3
"""Round-7 live GLO-30 dune-crest orientation field over the course window.

Real flight-adjacent terrain data (public Copernicus GLO-30, anonymous S3):
fetches the course-informed subwindow tiles (70.05-70.55E, 26.98-27.43N),
reprojects to UTM 42N at 30 m, builds the multi-scale GST orientation field
(docs/paleochannel_course.md s5a/s5b) and records the real dune-field
orientation statistics -- the quantitative reality check against Kar (2020)
PINSA 86:405-417 (NE-SW linear dunes + NW-SE transverse chains near Tanot,
i.e. a MULTI-PHASE dune field; Ewing et al. 2006) -- plus the Gate-2.5
field product for future scans.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

COURSE_BBOX = [70.05, 26.98, 70.55, 27.43]   # docs/paleochannel_course.md s3
OUT_STATS = ROOT / "state" / "glo30_orientation_stats.json"
OUT_NPZ = ROOT / "data" / "glo30" / "orientation_field_coursewindow.npz"
OUT_PLATE = (ROOT / "outputs" / "figures" /
             "thar_course_glo30_dune_orientation_plate_300dpi.png")
OUT_PLATE_MANIFEST = Path(str(OUT_PLATE) + ".manifest.json")


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    from subterra_sar.discovery.dune_orientation import (
        DuneOrientationField, axial_diff_deg, axial_modes_deg,
        crest_skeleton_lines)
    from subterra_sar.ingest.glo30 import (
        fetch_glo30_utm, glo30_tiles_for_bbox,
        orientation_field_from_glo30)

    tel = {"utc_start": utc_now(), "bbox": COURSE_BBOX,
           "source": "s3://copernicus-dem-30m (anonymous AWS open data)"}
    dem, dmeta = fetch_glo30_utm(COURSE_BBOX, dst_epsg=32642, dst_res_m=30.0)
    tel["dem"] = {k: dmeta[k] for k in
                  ("epsg", "pixel_m", "shape", "tiles")}
    tel["dem"]["elevation_min_max_m"] = [round(float(np.nanmin(dem)), 1),
                                         round(float(np.nanmax(dem)), 1)]

    field = orientation_field_from_glo30(COURSE_BBOX, dst_epsg=32642,
                                         dst_res_m=30.0)
    valid = field.valid
    az = field.azimuth_deg[valid]
    coh = field.coherence[valid]
    rel = field.relief_m[valid]
    modes = axial_modes_deg(az, coh * rel)

    # per-mode fractions via axial distance to each mode (bimodal support)
    fr = []
    for m in modes:
        d = np.array([axial_diff_deg(a, m) for a in
                      np.linspace(0, 179, 180)])  # noqa: F841 (doc helper)
    weights = coh * np.maximum(rel, 1e-6)
    mode_frac = []
    if len(modes) == 2:
        d0 = np.array([axial_diff_deg(a, modes[0]) for a in az])
        d1 = np.array([axial_diff_deg(a, modes[1]) for a in az])
        near0 = d0 <= d1
        mode_frac = [round(float((weights[near0]).sum() / weights.sum()), 4),
                     round(float((weights[~near0]).sum() / weights.sum()), 4)]
    else:
        mode_frac = [1.0]

    lines = crest_skeleton_lines(field)
    # expected paleo-valley course direction (Tanot->Shahgarh reach):
    # ~N-S / NNE-SSW (course doc s5): compute nearest-mode axial difference
    stats = {
        "status": "OK",
        "bbox": COURSE_BBOX,
        "window": "course_subwindow",
        "source": "s3://copernicus-dem-30m (anonymous)",
        "tiles": dmeta["tiles"],
        "grid": {"epsg": dmeta["epsg"], "pixel_m": dmeta["pixel_m"],
                 "shape": dmeta["shape"]},
        "elevation_min_max_m": tel["dem"]["elevation_min_max_m"],
        "valid_fraction": round(float(valid.mean()), 4),
        "valid_pixels": int(valid.sum()),
        "coherence_median": round(float(np.median(coh)), 4),
        "relief_median_m": round(float(np.median(rel)), 2),
        "relief_p90_m": round(float(np.percentile(rel, 90)), 2),
        "crest_azimuth_modes_deg": [round(float(m), 2) for m in modes],
        "mode_weight_fractions": mode_frac,
        "wavelength_m": (None if field.wavelength_m is None
                         else round(float(field.wavelength_m), 1)),
        "crest_skeleton_lines": len(lines),
        "kar2020_reality_check": {
            "kar_claim": ("AOI mixes NE-SW linear dunes with NW-SE "
                          "transverse chains near Tanot (multi-phase "
                          "field); mapped paleo-valley runs N-S/NNE-SSW, "
                          "~25-45 km west of the old AOI centre"),
            "measured_modes": [round(float(m), 2) for m in modes],
            "expected_channel_vs_crest_delta_deg": "20-45 (course doc s5)",
            "interdune_delta_deg": "0-10 (by construction)"},
        "dem_sha_note": ("orientation field derives from the public GLO-30 "
                          "mosaic; deterministic from bucket state"),
        "utc": utc_now(),
    }
    OUT_STATS.write_text(json.dumps(stats, indent=1, sort_keys=True) + "\n")
    print(json.dumps(stats, indent=1))

    OUT_NPZ.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        OUT_NPZ,
        azimuth_deg=np.where(valid, field.azimuth_deg, np.nan).astype(
            np.float32),
        coherence=field.coherence.astype(np.float32),
        relief_m=field.relief_m.astype(np.float32),
        valid=valid,
        x0=np.float64(field.x0), y0=np.float64(field.y0),
        pixel_m=np.float64(field.pixel_m), epsg=np.int64(dmeta["epsg"]),
        wavelength_m=(np.float64(field.wavelength_m)
                      if field.wavelength_m is not None else np.float64(np.nan)))
    tel["field_npz"] = str(OUT_NPZ.relative_to(ROOT))
    tel["field_npz_sha256"] = sha256(OUT_NPZ)
    tel["utc_end"] = utc_now()
    (ROOT / "state" / "glo30_orientation_fetch_telemetry.json").write_text(
        json.dumps(tel, indent=1, sort_keys=True) + "\n")

    # ---- plate: elevation / azimuth / coherence / relief -----------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    px = field.pixel_m
    ext = [field.x0, field.x0 + field.shape[1] * px,
           field.y0 - field.shape[0] * px, field.y0]
    from matplotlib.colors import hsv_to_rgb
    az_rgb = hsv_to_rgb(np.stack([
        np.where(valid, field.azimuth_deg, 0) / 180.0 * 0.85,
        np.clip(np.where(valid, field.coherence, 0), 0, 1) * 0.9,
        np.where(valid, 1.0, 0.15)], axis=-1))
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 11.0), dpi=300,
                             constrained_layout=True)
    ax = axes[0, 0]
    im = ax.imshow(dem, cmap="terrain", extent=ext)
    ax.set_title("Copernicus GLO-30 elevation (m), course subwindow\n"
                 "70.05-70.55E, 26.98-27.43N (UTM 42N @ 30 m)", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="m")
    ax = axes[0, 1]
    ax.imshow(az_rgb, extent=ext)
    ax.set_title("Crest azimuth (hue) x coherence (saturation)\n"
                 f"modes: {', '.join(f'{m:.1f} deg' for m in modes)}",
                 fontsize=8)
    ax = axes[1, 0]
    im = ax.imshow(np.where(valid, field.relief_m, np.nan), cmap="viridis",
                   vmin=0, vmax=float(np.percentile(rel, 98)), extent=ext)
    ax.set_title("Local dune relief (m, chosen GST scale)", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="m")
    ax = axes[1, 1]
    im = ax.imshow(np.where(valid, field.coherence, np.nan), cmap="magma",
                   vmin=0, vmax=1, extent=ext)
    ax.set_title("GST coherence ((l1-l2)/(l1+l2))^2", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82)
    for a in axes.flat:
        a.tick_params(labelsize=6)
    fig.savefig(OUT_PLATE)
    plt.close(fig)

    import scipy, skimage, shapely  # noqa: F401
    OUT_PLATE_MANIFEST.write_text(json.dumps({
        "artifact": str(OUT_PLATE.relative_to(ROOT)),
        "mode": "live terrain (public Copernicus GLO-30)",
        "bbox": COURSE_BBOX,
        "tiles": dmeta["tiles"],
        "sha256": sha256(OUT_PLATE),
        "synthetic": False, "target": "thar_jaisalmer_core",
        "window": "course_subwindow",
        "software": {"matplotlib": matplotlib.__version__,
                     "numpy": np.__version__, "scipy": scipy.__version__,
                     "scikit-image": skimage.__version__,
                     "shapely": shapely.__version__},
        "utc": utc_now()}, indent=1, sort_keys=True) + "\n")
    print("plate ->", OUT_PLATE)
    print("npz ->", OUT_NPZ)
    print("stats ->", OUT_STATS)


if __name__ == "__main__":
    main()
