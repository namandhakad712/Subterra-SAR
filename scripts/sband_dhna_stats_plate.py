#!/usr/bin/env python3
"""Round-7 S-band DHNA in-scene statistics + course-window plate.

Real flight data (Bhoonidhi NISAR_S2_UR_GCOV_036_113_A_015_3700_DHNA_A,
2026-11-25T00:37:01Z, Actions run 46435088087). Computes the in-scene
gamma-0 statistics that re-estimate the [UNVERIFIED] -18 dB S-band prior
(docs/literature_review.md row 11; docs/paleochannel_course.md s5
background-matching note) and renders the first S-band plate over the
course-informed subwindow (70.30E, 27.20N).
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

GRANULE = ("NISAR_S2_UR_GCOV_036_113_A_015_3700_DHNA_A_20261125T003701_"
           "20261125T003738_P00500_M_F_I_001")
NPZ = ROOT / "data" / "bhoonidhi" / f"{GRANULE}_course_subwindow_subtile.npz"
OUT_STATS = ROOT / "state" / "sband_dhna_inscene_stats.json"
OUT_PLATE = ROOT / "outputs" / "figures" / "thar_course_sband_dhna_plate_300dpi.png"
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
    d = np.load(NPZ)
    hh = np.asarray(d["HH"], float)
    hv = np.asarray(d["HV"], float)
    x, y = d["x"], d["y"]
    epsg = int(d["epsg"])
    pixel_m = float(np.median(np.diff(x)))

    hh_db = 10.0 * np.log10(np.maximum(hh, 1e-12))
    hv_db = 10.0 * np.log10(np.maximum(hv, 1e-12))
    qs = (1, 5, 25, 50, 75, 95, 99)

    # scene-adaptive background: median of the lower half (featureless sand
    # proxy) vs plain median; the -18 dB prior re-estimate both ways
    low = hh_db[hh_db < np.median(hh_db)]
    background_lowhalf_db = float(np.median(low))

    stats = {
        "artifact": str(NPZ.relative_to(ROOT)),
        "granule_id": GRANULE,
        "acquisition_utc": "2026-11-25T00:37:01Z",
        "source": "bhoonidhi-api.nrsc.gov.in (Actions run 46435088087)",
        "window": "course_subwindow",
        "center_lon_lat": [70.30, 27.20],
        "half_m": 25000.0,
        "epsg": epsg,
        "pixel_m": pixel_m,
        "shape": [int(v) for v in hh.shape],
        "hh_db_percentiles": {
            str(q): round(float(np.percentile(hh_db, q)), 3) for q in qs},
        "hv_db_percentiles": {
            str(q): round(float(np.percentile(hv_db, q)), 3) for q in qs},
        "hh_mean_db": round(float(hh_db.mean()), 3),
        "hv_mean_db": round(float(hv_db.mean()), 3),
        "hv_over_hh_db": {
            "p5": round(float(np.percentile(
                10 * np.log10(np.maximum(hv, 1e-12) / np.maximum(hh, 1e-12)),
                5)), 3),
            "median": round(float(np.percentile(
                10 * np.log10(np.maximum(hv, 1e-12) / np.maximum(hh, 1e-12)),
                50)), 3),
            "p95": round(float(np.percentile(
                10 * np.log10(np.maximum(hv, 1e-12) / np.maximum(hh, 1e-12)),
                95)), 3)},
        "indicator_pixel_fractions": {
            "hh_lt_-16dB": round(float((hh_db < -16).mean()), 5),
            "hh_lt_-18dB": round(float((hh_db < -18).mean()), 5),
            "hh_lt_-20dB": round(float((hh_db < -20).mean()), 5)},
        "prior_re_estimate": {
            "unverified_prior_db": -18.0,
            "scene_median_db": round(float(np.median(hh_db)), 3),
            "lowhalf_median_db": round(background_lowhalf_db, 3),
            "finding": ("Real S-band DHNA course-window scene median is "
                        f"{np.median(hh_db):.2f} dB, ~4 dB above the "
                        "[UNVERIFIED] -18 dB prior; the S<-16 dB indicator "
                        f"would flag {float((hh_db < -16).mean())*100:.1f}% "
                        "of pixels, not the intended 2-3%. Gate-1 S-band "
                        "background must be estimated per-scene (median / "
                        "low-half median), never from the stale prior.")},
        "sha256": sha256(NPZ),
        "utc": utc_now(),
    }
    OUT_STATS.write_text(json.dumps(stats, indent=1, sort_keys=True) + "\n")
    print("stats ->", OUT_STATS)

    # ---- plate: HH dB / HV dB / HV:HH ratio + histogram ----------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    ratio_db = 10 * np.log10(np.maximum(hv, 1e-12) / np.maximum(hh, 1e-12))
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 11.0), dpi=300,
                             constrained_layout=True)
    ext = [float(x[0]) - pixel_m / 2, float(x[-1]) + pixel_m / 2,
           float(y[-1]) - pixel_m / 2, float(y[0]) + pixel_m / 2]

    ax = axes[0, 0]
    im = ax.imshow(hh_db, origin="upper", cmap="gray", vmin=-22, vmax=-6,
                   extent=ext)
    ax.set_title("S-band HH backscatter (dB), NISAR_S2_UR 036_113_A_015 DHNA\n"
                 "2026-11-25 -- course subwindow (70.30E, 27.20N, 50x50 km)",
                 fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")

    ax = axes[0, 1]
    im = ax.imshow(hv_db, origin="upper", cmap="gray", vmin=-26, vmax=-10,
                   extent=ext)
    ax.set_title("S-band HV backscatter (dB)", fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")

    ax = axes[1, 0]
    im = ax.imshow(ratio_db, origin="upper", cmap="viridis", vmin=-10,
                   vmax=0, extent=ext)
    ax.set_title("HV/HH ratio (dB) -- dune-surface roughness proxy",
                 fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.82, label="dB")

    ax = axes[1, 1]
    ax.hist(hh_db.ravel(), bins=200, range=(-28, -2), color="#444444")
    ax.axvline(-18.0, color="tab:red", ls="--", lw=1.0,
               label="-18 dB prior [UNVERIFIED]")
    ax.axvline(float(np.median(hh_db)), color="tab:blue", ls="-", lw=1.0,
               label=f"scene median {np.median(hh_db):.2f} dB")
    ax.axvline(background_lowhalf_db, color="tab:green", ls=":", lw=1.0,
               label=f"low-half median {background_lowhalf_db:.2f} dB")
    ax.set_title("HH histogram: prior vs real in-scene background",
                 fontsize=8)
    ax.set_xlabel("S-band HH (dB)", fontsize=8)
    ax.set_ylabel("pixels", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.legend(fontsize=7)

    for a in axes.flat:
        a.tick_params(labelsize=6)
    OUT_PLATE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PLATE)
    plt.close(fig)

    import scipy, skimage, shapely  # noqa: F401 -- software manifest
    manifest = {
        "artifact": str(OUT_PLATE.relative_to(ROOT)),
        "mode": "live (real flight S-band, Bhoonidhi)",
        "granule_id": GRANULE,
        "acquisition_utc": "2026-11-25T00:37:01Z",
        "source_subtile": str(NPZ.relative_to(ROOT)),
        "source_subtile_sha256": stats["sha256"],
        "sha256": sha256(OUT_PLATE),
        "synthetic": False,
        "target": "thar_jaisalmer_core",
        "window": "course_subwindow",
        "software": {
            "matplotlib": matplotlib.__version__,
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "scikit-image": skimage.__version__,
            "shapely": shapely.__version__,
        },
        "utc": utc_now(),
    }
    OUT_PLATE_MANIFEST.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    print("plate ->", OUT_PLATE)


if __name__ == "__main__":
    main()
