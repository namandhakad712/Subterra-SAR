"""Agent 6 -- Publication visualization plates (300 DPI, 4-panel)."""
from __future__ import annotations

from pathlib import Path

import numpy as np


def _north_arrow(ax):
    ax.annotate("N", xy=(0.965, 0.93), xytext=(0.965, 0.83),
                xycoords="axes fraction", ha="center", va="center",
                fontsize=11, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color="black"))


def _scale_bar(ax, x0_km, y0_km, length_km=2.0):
    ax.plot([x0_km, x0_km + length_km], [y0_km, y0_km], "w-", lw=3,
            solid_capstyle="butt", zorder=10)
    ax.plot([x0_km, x0_km + length_km], [y0_km, y0_km], "k-", lw=1,
            solid_capstyle="butt", zorder=11)
    ax.text(x0_km + length_km / 2.0, y0_km + 0.15 * length_km,
            f"{length_km:g} km", color="k", ha="center", fontsize=7, zorder=12)


def make_plate(scene, dec, det, result, out_path, dpi=300):
    """4-panel comparative plate:
    (a) optical proxy, (b) surface radar S-HH dB, (c) L-band subsurface
    delta-sigma, (d) S_anom + extracted vector network (verified in red,
    gate-rejected in grey).
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    px = scene["pixel_size_m"]
    rows, cols = scene["shape"]
    extent = [0, cols * px / 1000.0, 0, rows * px / 1000.0]  # UTM km (local)

    ndvi = scene["ndvi"]
    optical = np.stack([
        np.clip(0.80 - 0.55 * ndvi, 0, 1),
        np.clip(0.62 + 0.45 * ndvi, 0, 1),
        np.clip(0.45 - 0.25 * ndvi, 0, 1)], axis=-1)

    screened_ids = {s["candidate_id"] for s in result["screened"]}
    verified_ids = {v["properties"]["candidate_id"] for v in result["verified"]}

    fig, axes = plt.subplots(2, 2, figsize=(13.0, 12.0), dpi=dpi,
                             constrained_layout=True)
    ax = axes[0, 0]
    ax.imshow(optical, extent=extent, origin="upper")
    ax.set_title("(a) Optical proxy (NDVI-derived, SYNTHETIC)", fontsize=10)

    ax = axes[0, 1]
    im = ax.imshow(dec["s_hh_db"], extent=extent, origin="upper",
                   cmap="gray", vmin=-24, vmax=-12)
    ax.set_title("(b) Surface radar baseline S-HH (dB)", fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.75, label="dB")

    ax = axes[1, 0]
    im = ax.imshow(dec["delta_sigma_sub_db"], extent=extent, origin="upper",
                   cmap="RdBu_r", vmin=-6, vmax=12)
    ax.set_title(r"(c) L-band subsurface $\Delta\sigma_{sub}$ (dB)", fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.75, label="dB")

    ax = axes[1, 1]
    vmax = float(np.nanpercentile(dec["s_anom"], 99.9))
    im = ax.imshow(np.clip(dec["s_anom"], 0, vmax), extent=extent,
                   origin="upper", cmap="inferno", vmin=0, vmax=vmax)
    ax.set_title(r"(d) Composite $S_{anom}$ + extracted network", fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.75, label="S_anom (clipped p99.9)")

    for cand in det["candidates"]:
        pts = np.asarray(cand.polyline_xy) / 1000.0
        x = extent[0] + (pts[:, 0] - pts[:, 0].min()) * 0  # keep local frame
        # polyline_xy is already anchored at x0; shift into plate frame
        x = pts[:, 0] - scene["utm"]["x0"] / 1000.0
        y = pts[:, 1] - (scene["utm"]["y_top"] - rows * px) / 1000.0
        if cand.candidate_id in verified_ids:
            ax.plot(x, y, "-", color="#00e5ff", lw=1.8, zorder=6)
        elif cand.candidate_id in screened_ids:
            ax.plot(x, y, "-", color="lime", lw=1.4, zorder=5)
        else:
            ax.plot(x, y, "-", color="white", lw=1.1, alpha=0.85, zorder=5)

    for ax in axes.flat:
        ax.set_xlabel("Easting (km, local UTM frame)", fontsize=8)
        ax.set_ylabel("Northing (km, local UTM frame)", fontsize=8)
        ax.tick_params(labelsize=7)
        _north_arrow(ax)
    _scale_bar(axes[0, 0], extent[0] + 1.0, extent[2] - 2.2)

    legend = [
        Line2D([0], [0], color="#00e5ff", lw=2,
               label="Verified (Gates 1-4 + MC p<0.001)"),
        Line2D([0], [0], color="lime", lw=2, label="Gate-surviving (pending MC)"),
        Line2D([0], [0], color="white", lw=2, label="Gate-rejected candidate"),
    ]
    axes[1, 1].legend(handles=legend, loc="lower left", fontsize=6.5,
                      framealpha=0.6)

    fig.suptitle(
        f"Project SubTerra-SAR — {scene['target_id']} — SYNTHETIC VALIDATION "
        f"SCENE (non-flight)\nseed={scene['seed']}, {rows*px/1000:.1f} km tile, "
        f"EPSG:{scene['epsg']}, granules "
        f"{scene['granule_ids']['L'][:34]}…", fontsize=11)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi)
    plt.close(fig)
    return str(out_path)


def make_gate_funnel(result, out_path, dpi=300):
    """Candidates -> per-gate rejections -> verified funnel chart."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    gc = result["gate_counts"]
    stages = ["Raw components", "Candidates\n(post pre-filter)",
              "G1 infra", "G2 dune", "G3 moist", "G4 multimodal",
              "Verified"]
    values = [result["raw_components"], result["n_candidates"],
              result["n_candidates"] - gc["GATE1"],
              result["n_candidates"] - gc["GATE1"] - gc["GATE2"],
              result["n_candidates"] - gc["GATE1"] - gc["GATE2"] - gc["GATE3"],
              len(result["screened"]), len(result["verified"])]
    fig, ax = plt.subplots(figsize=(9, 5), dpi=dpi, constrained_layout=True)
    bars = ax.bar(stages, values,
                  color=["#8c8c8c", "#5c6bc0", "#ef5350", "#ef5350",
                         "#ef5350", "#26a69a", "#2e7d32"])
    for b, v in zip(bars, values):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.05, str(v),
                ha="center", fontsize=9)
    ax.set_ylabel("count")
    ax.set_title(f"Falsification funnel — {result['target_id']} "
                 "(SYNTHETIC VALIDATION)", fontsize=11)
    ax.set_ylim(0, max(values) * 1.2)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi)
    plt.close(fig)
    return str(out_path)
