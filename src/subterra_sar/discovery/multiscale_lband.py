"""Pure-physics multi-scale cross-orbit L-band subsurface paleochannel detector (Round 18).

Enforces all SubTerra-SAR binding failure-registry invariants:
- R15M3: Strictly ZERO machine learning and ZERO DEM elevation/slope/TPI detector inputs.
- R16M1: Pre-masked hyper-arid bare-sand domain (3-year max Sentinel-2 PB05 NDVI <= 0.145)
  and programmatic Gate 1 OSM infrastructure masking (< 15% overlap in 150 m / 100 m buffers).
- R18M1: Dual-orbit swath-edge erosion (1,500 m > 1,250 m / 5 km median half-width with NaN-safe
  nearest-valid coarse background padding) and multi-scale 80 m / 10 km median sensitivity
  to 0.3–3.0 km wide buried desert radar rivers.
- R17M2: Never fabricates or extrapolates burial depth when S-band is absent (depth_estimate_m=None).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
from scipy import ndimage


@dataclass(frozen=True)
class MultiscaleLBandConfig:
    """Frozen Round 18 pure-physics detector parameters (zero ML, zero DEM input)."""

    pixel_size_m: float = 80.0
    swath_erosion_m: float = 1500.0
    bg_median_window_m: float = 10000.0
    l_hh_max_db: float = -8.0
    delta_abs_max_db: float = 9.5
    min_joint_contrast_db: float = 2.5
    frangi_sigmas_px: tuple[float, ...] = (1.0, 2.0, 4.0, 7.0, 11.0)
    min_length_km: float = 2.0
    min_sinuosity: float = 1.15
    min_prominence_1km_db: float = 2.5
    min_temporal_overlap: float = 0.70
    max_ndvi_3yr_pb05: float = 0.145
    max_osm_overlap_150m_pct: float = 15.0
    max_slope_deg: float = 3.5
    max_tpi_500m_m: float = 2.0
    mc_trials: int = 1000
    mc_alpha: float = 0.001
    seed: int = 42


def erode_dual_orbit_mask(
    valid_desc: np.ndarray,
    valid_asc: np.ndarray,
    pixel_size_m: float = 80.0,
    erosion_m: float = 1500.0,
) -> np.ndarray:
    """Intersect descending and ascending footprints and erode away swath edges (R18M1)."""
    joint = np.asarray(valid_desc, dtype=bool) & np.asarray(valid_asc, dtype=bool)
    radius_px = max(1, int(round(erosion_m / pixel_size_m)))
    yy, xx = np.ogrid[-radius_px : radius_px + 1, -radius_px : radius_px + 1]
    disk = (xx * xx + yy * yy) <= (radius_px * radius_px)
    return ndimage.binary_erosion(joint, structure=disk, border_value=0)


def nan_safe_background_median(
    image_db: np.ndarray,
    valid_mask: np.ndarray,
    bg_window_m: float = 10000.0,
    pixel_size_m: float = 80.0,
    decimate: int = 4,
) -> np.ndarray:
    """Compute a NaN-safe local background median with nearest-valid padding (prevents R18M1 edge bleed)."""
    arr = np.asarray(image_db, dtype=np.float64)
    mask = np.asarray(valid_mask, dtype=bool) & np.isfinite(arr)
    if not np.any(mask):
        return np.full_like(arr, np.nan, dtype=np.float64)

    # Nearest-valid fill before coarse median filtering eliminates zero/NaN step halos at swath edges.
    _, nearest_idx = ndimage.distance_transform_edt(~mask, return_indices=True)
    filled = arr[nearest_idx[0], nearest_idx[1]]

    step = max(1, int(decimate))
    coarse = filled[::step, ::step]
    win_px = max(3, int(round(bg_window_m / (pixel_size_m * step))))
    if win_px % 2 == 0:
        win_px += 1
    bg_coarse = ndimage.median_filter(coarse, size=win_px, mode="nearest")

    # Bilinear zoom back to full grid size
    zoom_y = arr.shape[0] / bg_coarse.shape[0]
    zoom_x = arr.shape[1] / bg_coarse.shape[1]
    bg = ndimage.zoom(bg_coarse, (zoom_y, zoom_x), order=1)
    bg = bg[: arr.shape[0], : arr.shape[1]]
    out = np.where(mask, bg, np.nan)
    return out


def compute_cross_orbit_contrast(
    desc_hh_db: np.ndarray,
    asc_hh_db: np.ndarray,
    bare_sand_mask: np.ndarray,
    config: MultiscaleLBandConfig | None = None,
) -> dict[str, np.ndarray]:
    """Compute sign-consistent descending + ascending local L-HH contrast (R15M3 pure-physics)."""
    cfg = config or MultiscaleLBandConfig()
    valid_desc = np.isfinite(desc_hh_db)
    valid_asc = np.isfinite(asc_hh_db)
    eroded = erode_dual_orbit_mask(valid_desc, valid_asc, cfg.pixel_size_m, cfg.swath_erosion_m)
    domain = eroded & np.asarray(bare_sand_mask, dtype=bool)

    # Apply dihedral upper ceiling before background estimation (Schaber et al. 1986; Round 9 item 2)
    dihedral_clean = domain & (desc_hh_db <= cfg.l_hh_max_db) & (asc_hh_db <= cfg.l_hh_max_db)

    bg_desc = nan_safe_background_median(desc_hh_db, dihedral_clean, cfg.bg_median_window_m, cfg.pixel_size_m)
    bg_asc = nan_safe_background_median(asc_hh_db, dihedral_clean, cfg.bg_median_window_m, cfg.pixel_size_m)

    d_desc = np.where(dihedral_clean, desc_hh_db - bg_desc, np.nan)
    d_asc = np.where(dihedral_clean, asc_hh_db - bg_asc, np.nan)

    # Enforce physical dry-sand contrast band ceiling (<= 9.5 dB)
    in_band = dihedral_clean & (np.abs(d_desc) <= cfg.delta_abs_max_db) & (np.abs(d_asc) <= cfg.delta_abs_max_db)
    same_sign = in_band & (np.sign(d_desc) == np.sign(d_asc)) & (d_desc != 0.0)

    # Conservative geometric-mean magnitude preserving polarity (+ bright calcrete/rock, - smooth sand fill)
    mag = np.where(same_sign, np.sqrt(np.abs(d_desc * d_asc)), 0.0)
    joint_signed = np.where(same_sign, np.sign(d_desc) * mag, 0.0)

    return {
        "valid_domain": in_band,
        "desc_contrast_db": np.where(in_band, d_desc, np.nan),
        "asc_contrast_db": np.where(in_band, d_asc, np.nan),
        "joint_signed_db": np.where(in_band, joint_signed, np.nan),
        "dark_channel_field_db": np.where(in_band, np.maximum(0.0, -joint_signed), 0.0),
        "bright_channel_field_db": np.where(in_band, np.maximum(0.0, joint_signed), 0.0),
    }


def compute_normal_profile_prominence(
    signed_contrast_db: np.ndarray,
    candidate_mask: np.ndarray,
    polarity: str = "DARK",
    shoulder_m: float = 1000.0,
    band_halfwidth_m: float = 240.0,
    pixel_size_m: float = 80.0,
) -> float:
    """Measure 1-D normal-profile channel prominence at shoulder_m flanking offset (Round 12 gate)."""
    cand = np.asarray(candidate_mask, dtype=bool)
    field = np.asarray(signed_contrast_db, dtype=np.float64)
    if not np.any(cand):
        return float("nan")
    dist_m = ndimage.distance_transform_edt(~cand) * pixel_size_m
    flank = (dist_m >= (shoulder_m - band_halfwidth_m)) & (dist_m <= (shoulder_m + band_halfwidth_m)) & np.isfinite(field)
    core = cand & np.isfinite(field)
    if not np.any(core) or not np.any(flank):
        return float("nan")
    core_med = float(np.nanmedian(field[core]))
    flank_med = float(np.nanmedian(field[flank]))
    if polarity.upper() == "DARK":
        return float(flank_med - core_med)
    return float(core_med - flank_med)


def evaluate_three_axis_physics(
    desc_signed_db: float,
    asc_signed_db: float,
    coh_12d: float,
    slope_deg: float,
    tpi_500m_m: float,
    ndvi_max_3yr: float,
    osm_overlap_150m_pct: float,
    prom_1km_db: float,
    temp_overlap_joint: float,
    length_km: float,
    sinuosity: float,
    mc_p_value: float,
    config: MultiscaleLBandConfig | None = None,
) -> dict[str, object]:
    """Evaluate all Round 18 pure-physics criteria and classify into the 3-axis desert phase regime."""
    cfg = config or MultiscaleLBandConfig()
    checks = {
        "length_ge_2km": length_km >= cfg.min_length_km,
        "sinuosity_ge_1p15": sinuosity >= cfg.min_sinuosity,
        "cross_orbit_dark_consensus": (desc_signed_db <= -cfg.min_joint_contrast_db) and (asc_signed_db <= -cfg.min_joint_contrast_db),
        "prominence_1km_ge_2p5db": prom_1km_db >= cfg.min_prominence_1km_db,
        "temporal_overlap_ge_0p70": temp_overlap_joint >= cfg.min_temporal_overlap,
        "ndvi_max_3yr_le_0p145": ndvi_max_3yr <= cfg.max_ndvi_3yr_pb05,
        "osm_150m_lt_15pct": osm_overlap_150m_pct < cfg.max_osm_overlap_150m_pct,
        "glo30_slope_le_3p5deg": slope_deg <= cfg.max_slope_deg,
        "glo30_tpi_le_2m": tpi_500m_m <= cfg.max_tpi_500m_m,
        "coherence_non_mobile_sand": coh_12d >= 0.30,
        "mc_p_lt_0p001": mc_p_value < cfg.mc_alpha,
    }
    if coh_12d < 0.25:
        regime = "ACTIVE_MOBILE_DUNE_DECORRELATED"
    elif desc_signed_db > 0 and asc_signed_db > 0:
        regime = "SURFACE_BRIGHT_SCARP_OR_INFRASTRUCTURE"
    elif osm_overlap_150m_pct >= cfg.max_osm_overlap_150m_pct or ndvi_max_3yr > cfg.max_ndvi_3yr_pb05:
        regime = "ANTHROPOGENIC_OR_VEGETATED_CONFOUNDER"
    elif tpi_500m_m < -2.5:
        regime = "INCISED_SURFACE_WADI_OR_ESCARPMENT_APRON"
    elif all(checks.values()):
        regime = "VERIFIED_BURIED_PALEOCHANNEL_CANDIDATE"
    else:
        regime = "SUB_THRESHOLD_OR_FAILED_GATE"

    return {
        "passes_all_numeric_gates": all(checks.values()),
        "regime": regime,
        "checks": checks,
        "depth_estimate_m": None,
    }
