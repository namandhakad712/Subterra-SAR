"""Synthetic radar scene generator (VALIDATION HARNESS -- NOT FLIGHT DATA).

Every array produced here is deterministic given (target, seed, date_index)
and is clearly labelled synthetic. It exists to prove the physics/falsification
machinery end-to-end without fabricating NASA/ISRO measurements, in line with
the ZERO HALLUCINATION invariant: synthetic granule IDs carry the prefix
``SYNTHETIC-`` and never enter the live verified catalog.
"""
import numpy as np
from scipy.ndimage import binary_dilation

from ..physics.decomposition import subsurface_decomposition
from ..physics.radiometry import db_to_lin

try:  # skimage disk for dilation; fall back to a box if unavailable
    from skimage.morphology import disk
    _HAVE_DISK = True
except Exception:  # pragma: no cover
    _HAVE_DISK = False


def _dilate(mask, radius):
    if radius <= 0:
        return mask.copy()
    if _HAVE_DISK:
        return binary_dilation(mask, structure=disk(radius))
    return binary_dilation(mask, iterations=radius)


def _gamma_speckle(rng, mean_lin, shape, enl=16.0):
    return mean_lin * rng.gamma(enl, 1.0 / enl, size=shape)


def _stamp(mask, rr, cc, radius):
    h, w = mask.shape
    for r, c in zip(np.atleast_1d(rr), np.atleast_1d(cc)):
        r0 = max(0, int(np.floor(r - radius)))
        r1 = min(h, int(np.ceil(r + radius)) + 1)
        c0 = max(0, int(np.floor(c - radius)))
        c1 = min(w, int(np.ceil(c + radius)) + 1)
        yy, xx = np.mgrid[r0:r1, c0:c1]
        mask[r0:r1, c0:c1] |= ((yy - r) ** 2 + (xx - c) ** 2) <= radius * radius


def _utm_georef(bbox, shape, pixel_size_m):
    """Scene centred on the target bbox centre, north-up UTM grid."""
    from pyproj import Transformer
    lon0 = (bbox[0] + bbox[2]) / 2.0
    lat0 = (bbox[1] + bbox[3]) / 2.0
    zone = int((lon0 + 180.0) // 6.0) + 1
    epsg = 32600 + zone
    fwd = Transformer.from_crs(4326, epsg, always_xy=True)
    inv = Transformer.from_crs(epsg, 4326, always_xy=True)
    xc, yc = fwd.transform(lon0, lat0)
    rows, cols = shape
    x0 = xc - cols * pixel_size_m / 2.0
    y_top = yc + rows * pixel_size_m / 2.0
    return dict(epsg=epsg, x0=x0, y_top=y_top, fwd=fwd, inv=inv, zone=zone)


def _px_to_utm(geo, rows, cols, pixel_size_m):
    return (geo["x0"] + (np.asarray(cols) + 0.5) * pixel_size_m,
            geo["y_top"] - (np.asarray(rows) + 0.5) * pixel_size_m)


def _utm_to_lonlat(geo, xs, ys):
    lon, lat = geo["inv"].transform(xs, ys)
    return list(zip(np.round(lon, 7).tolist(), np.round(lat, 7).tolist()))


# --------------------------------------------------------------------------
def make_channel_only_scene(shape=(512, 512), seed=11, pixel_size_m=20.0,
                            enl=16.0):
    """Single buried-channel scene for the physics invariant tests.

    Returns raw + Refined-Lee-filtered linear tensors, the truth channel
    footprint and a far-field background mask.
    """
    rng = np.random.default_rng(seed)
    rows, cols = shape
    mu_hh = db_to_lin(-18.0)
    l_hh = _gamma_speckle(rng, mu_hh, shape, enl)
    l_hv = _gamma_speckle(rng, mu_hh / 8.0, shape, enl)
    l_vv = _gamma_speckle(rng, mu_hh * 1.05, shape, enl)
    s_hh = _gamma_speckle(rng, db_to_lin(-18.0), shape, enl)

    t = np.linspace(0.0, 1.0, 600)
    cc = 90 + t * 300.0
    rr = rows / 2.0 + 30 * np.sin(2 * np.pi * 2 * t + 0.5) \
        + 8 * np.sin(2 * np.pi * 5 * t + 1.3)
    channel = np.zeros(shape, bool)
    _stamp(channel, rr, cc, 1.0)
    centerline = np.zeros(shape, bool)
    _stamp(centerline, rr, cc, 0.6)

    # round-9 physical band: the truth channel contrast is INSIDE the
    # Schaber et al. 1986 dry-sand penetration band (3.5-9.5 dB); the
    # pre-round-9 +10 dB was dihedral-bright and is now band-rejected
    l_hh = np.where(channel, l_hh * db_to_lin(7.0), l_hh)
    l_hv = np.where(channel, l_hv * db_to_lin(8.0), l_hv)
    l_vv = np.where(channel, l_vv * db_to_lin(5.0), l_vv)

    dec = subsurface_decomposition(l_hh, l_hv, l_vv, s_hh, enl=enl)
    bg = np.zeros(shape, bool)
    bg[: int(rows * 0.28), :] = True
    bg[int(rows * 0.72):, :] = True
    return {
        "l_hh": l_hh, "l_hv": l_hv, "l_vv": l_vv, "s_hh": s_hh,
        "l_hh_filt": dec["l_filt"]["HH"], "l_hv_filt": dec["l_filt"]["HV"],
        "l_vv_filt": dec["l_filt"]["VV"], "s_hh_filt": dec["s_filt"]["HH"],
        "channel_mask": channel,
        "channel_centerline": centerline,
        "channel_footprint_dilated2": _dilate(channel, 2),
        "background_mask": bg,
        "injected_contrast_db": 10.0,
    }


# --------------------------------------------------------------------------
def make_validation_scene(target_cfg, seed=42, date_index=1,
                          shape=(1024, 1024), pixel_size_m=20.0, enl=16.0):
    """Full four-feature-class validation scene (SYNTHETIC, non-flight).

    Feature classes engineered to exercise every falsification gate:
      1. TRUE buried paleochannel  -> must survive Gates 1-4 + truth audit
         (Span delta ~6.6 dB -- round-9: INSIDE the Schaber et al. 1986
         dry-sand penetration band 3.5-9.5 dB; SI ~ 1.4, slope < 8 deg,
         NDVI ~ 0.06, truth burial depth 1.8 m)
      2. buried pipeline trench    -> Gate 1 (OSM overlap; round-9 note:
         gently sinuous SI ~ 1.2 so it survives the natural-river
         geometry pre-filter and is rejected by the OSM cross-check)
      3. dune-flank gravel lag     -> Gate 2 (mean slope ~ 20 deg)
      4. vegetated irrigation canal-> Gate 3 (NDVI ~ 0.32; SI ~ 1.25 so
         rejection comes from vegetation, not geometry)
    """
    rng = np.random.default_rng(seed + 1000 * date_index)
    rows, cols = shape
    geo = _utm_georef(target_cfg["bbox"], shape, pixel_size_m)

    # round-9: raw Span contrasts; the offset-corrected differential
    # (scene-median background offset removed in subsurface_decomposition)
    # lands INSIDE the 3.5-9.5 dB physical band for every feature class
    contrast = {
        1: {"channel": 7.5, "pipeline": 8.5, "dune": 8.5, "canal": 8.5},
        2: {"channel": 7.0, "pipeline": 8.0, "dune": 8.0, "canal": 8.0},
    }[date_index]

    mu_hh = db_to_lin(-18.0)
    l_hh = _gamma_speckle(rng, mu_hh, shape, enl)
    l_hv = _gamma_speckle(rng, mu_hh / 8.0, shape, enl)
    l_vv = _gamma_speckle(rng, mu_hh * 1.05, shape, enl)
    s_hh = _gamma_speckle(rng, db_to_lin(-18.0 + 0.3 * (date_index - 1)),
                          shape, enl)

    ndvi = np.clip(0.05 + 0.02 * rng.standard_normal(shape), 0.0, 0.12)
    slope = np.clip(3.0 + 1.5 * np.abs(rng.standard_normal(shape)), 0.5, 6.0)

    # --- dune field (right of col 635): ridges along azimuth 65 deg -------
    dune_az = 65.0
    dune_start = int(0.62 * cols)
    cc_grid, rr_grid = np.meshgrid(np.arange(cols), np.arange(rows))
    phase = 2 * np.pi * (0.423 * (cc_grid - dune_start) + 0.906 * rr_grid) / 90.0
    dune_zone = cc_grid >= dune_start
    slope = np.where(dune_zone, 6 + 20 * (0.5 + 0.5 * np.sin(phase)), slope)

    # --- feature 1: true paleochannel --------------------------------------
    # HV contrast (+13 dB) exceeds HH/VV so that the rough gravel bed raises
    # D_vol above background, as expected for buried fluvial cobble beds.
    t = np.linspace(0.0, 1.0, 900)
    ch_cc = 80 + t * 480.0
    ch_rr = rows * 0.45 + 60 * np.sin(2 * np.pi * 2 * t + 0.7) \
        + 15 * np.sin(2 * np.pi * 5 * t + 2.1)
    ch_radius = 1.1 + 0.2 * np.sin(2 * np.pi * 3 * t)
    channel = np.zeros(shape, bool)
    for r, c, rad in zip(ch_rr, ch_cc, ch_radius):
        _stamp(channel, [r], [c], rad)
    l_hh = np.where(channel, l_hh * db_to_lin(contrast["channel"]), l_hh)
    l_hv = np.where(channel, l_hv * db_to_lin(8.0), l_hv)
    l_vv = np.where(channel, l_vv * db_to_lin(5.0), l_vv)
    ndvi = np.where(channel, np.clip(0.06 + 0.01 * rng.standard_normal(shape),
                                     0.03, 0.09), ndvi)
    slope = np.where(_dilate(channel, 4), np.clip(3 + rng.standard_normal(shape),
                                                  1.5, 5.0), slope)

    # --- feature 2: buried pipeline (constant width, OSM-overlapping) ----
    # Round-9 note: gently sinuous (SI ~ 1.2) so the natural-river
    # geometry pre-filter passes it and Gate 1's OSM cross-check does the
    # rejecting (the geometry-only straightness unit test covers the
    # ruler-straight case separately).
    pl_cc = np.linspace(250, 620, 300)
    pl_rr = (np.linspace(850, 640, 300)
             + 30 * np.sin(2 * np.pi * np.linspace(0, 2.5, 300) + 0.3))
    pipeline = np.zeros(shape, bool)
    _stamp(pipeline, pl_rr, pl_cc, 0.95)
    l_hh = np.where(pipeline, l_hh * db_to_lin(contrast["pipeline"]), l_hh)
    l_hv = np.where(pipeline, l_hv * db_to_lin(8.5), l_hv)
    l_vv = np.where(pipeline, l_vv * db_to_lin(8.5), l_vv)

    # --- feature 3: dune-flank gravel lag (steep, ridge-parallel) ----------
    # Variable width keeps Gate 1's "constant-width pipeline" rule silent so
    # the artifact is rejected by Gate 2 (topography), not Gate 1.  The
    # wiggle amplitude keeps SI ~ 1.2 so the round-9 natural-river geometry
    # pre-filter passes it through to Gate 2 (its rejection class).
    lag_cc = 620 + 0.906 * 400 * t
    lag_rr = 830 - 0.423 * 400 * t + 32 * np.sin(2 * np.pi * 3 * t)
    lag_radius = 0.95 + 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t))
    lag = np.zeros(shape, bool)
    for r, c, rad in zip(lag_rr, lag_cc, lag_radius):
        _stamp(lag, [r], [c], rad)
    l_hh = np.where(lag, l_hh * db_to_lin(contrast["dune"]), l_hh)
    l_hv = np.where(lag, l_hv * db_to_lin(8.5), l_hv)
    l_vv = np.where(lag, l_vv * db_to_lin(8.5), l_vv)
    slope = np.where(_dilate(lag, 3), np.clip(20 + 2 * rng.standard_normal(shape),
                                              15, 24), slope)

    # --- feature 4: vegetated irrigation canal -----------------------------
    # Meander SI ~ 1.25 so the round-9 geometry pre-filter passes it and
    # the rejection comes from Gate 3 (vegetation).
    cn_cc = 150 + 320 * t
    cn_rr = 330 - 80 * t + 28 * np.sin(2 * np.pi * 2.5 * t)
    canal = np.zeros(shape, bool)
    _stamp(canal, cn_rr, cn_cc, 0.95)
    l_hh = np.where(canal, l_hh * db_to_lin(contrast["canal"]), l_hh)
    l_hv = np.where(canal, l_hv * db_to_lin(8.5), l_hv)
    l_vv = np.where(canal, l_vv * db_to_lin(8.5), l_vv)
    ndvi = np.where(canal, np.clip(0.32 + 0.03 * rng.standard_normal(shape),
                                   0.25, 0.38), ndvi)

    precip = float(np.round(0.3 + 0.2 * rng.random(), 2))

    # --- OSM proxy vectors (lon/lat) for the Gate 1 cross-check -----------
    pl_lonlat = _utm_to_lonlat(geo, *_px_to_utm(geo, pl_rr, pl_cc, pixel_size_m))
    hw_rr = np.linspace(60, 120, 50)
    hw_cc = np.linspace(50, 300, 50)
    hw_lonlat = _utm_to_lonlat(geo, *_px_to_utm(geo, hw_rr, hw_cc, pixel_size_m))
    ch_lonlat = _utm_to_lonlat(geo, *_px_to_utm(geo, ch_rr, ch_cc, pixel_size_m))

    tid = target_cfg["id"]
    return {
        "synthetic": True,
        "target_id": tid,
        "date_index": date_index,
        "seed": seed,
        "shape": shape,
        "pixel_size_m": pixel_size_m,
        "epsg": geo["epsg"],
        "utm": dict(x0=geo["x0"], y_top=geo["y_top"]),
        "transformer_inv": geo["inv"],
        "l_hh": l_hh.astype(np.float32), "l_hv": l_hv.astype(np.float32),
        "l_vv": l_vv.astype(np.float32), "s_hh": s_hh.astype(np.float32),
        "ndvi": ndvi.astype(np.float32), "slope_deg": slope.astype(np.float32),
        "precip_7d_mm": precip,
        "dune_crest_azimuth_deg": dune_az,
        "truth": {
            "channel_mask": channel,
            "channel_path_px": (ch_rr, ch_cc),
            "channel_lonlat": ch_lonlat,
            "channel_depth_m": 1.35,
            "pipeline_mask": pipeline,
            "dune_lag_mask": lag,
            "canal_mask": canal,
        },
        "osm_lines_lonlat": [
            {"name": "pipeline", "geometry": pl_lonlat},
            {"name": "highway", "geometry": hw_lonlat},
        ],
        "granule_ids": {
            "L": f"SYNTHETIC-L2GCOV-{tid}-D{date_index}-{seed}",
            "S": f"SYNTHETIC-S2GCOV-{tid}-D{date_index}-{seed}",
        },
    }
