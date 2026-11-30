"""Gate 2.5 machinery -- dune-crest orientation field + candidate alignment.

Implements docs/paleochannel_course.md section 5 (round 6 design,
Subagent 6-c): the interdune-corridor confounder flagged by the Gate-4
review of the real Thar plate (dark NE-SW interdune corridors mimic buried
channels).  Sources: Kar (2020) PINSA 86:405-417 (dune realignment along
the buried Saraswati margins; Tanot-Anupgarh transverse chains); Ewing,
Kocurek & Lake (2006) doi:10.1002/esp.1312 (multi-population crest
orientations); Scuderi (2019) doi:10.1016/j.aeolia.2019.04.001 (dune
orientation metrics); structure-tensor formulation (GST).

Pipeline (design items a-c of section 5; item a's GLO-30 fetch/settlement
masking is deferred to the live-scan workflow where egress is clean):

  * :func:`gradient_structure_tensor` -- multi-scale GST orientation field
    (sigma_g ~45 m gradient scale; integration windows 500/1000/2000/4000 m;
    per-pixel scale of maximum coherence; crest azimuth = eigenvector of the
    smaller eigenvalue; coherence ((l1-l2)/(l1+l2))^2; local relief; FFT
    dominant wavelength in the 0.5-5 km band).  The outer-product tensor is
    immune to the phase sign-flip of a sinusoidal dune field.
  * :func:`station_alignment_stats` -- candidate resampled to 100 m
    stations; local azimuth fit over +-150 m; crest-azimuth axial median in
    a 300 m buffer; per-station axial difference in [0, 90] deg (min over
    bimodal buffer modes, per the design's bimodality rule);
    coherence-and-relief-weighted mean delta; aligned-length fractions f10
    and f15; axial concentration (double-angle resultant); valid-coverage.
  * :func:`crest_skeleton_lines` + :func:`crest_crossing_fraction` -- the
    crest-crossing discriminator (interdunes never cross crest lines).
  * :func:`interdune_periodic` -- periodicity check (interdune corridors
    recur at roughly wavelength/2-to-wavelength spacing across the field).
  * :func:`gate25_dune_alignment` lives in
    ``discovery/adversarial_falsifier.py`` and slots between gates 2 and 3.

All arrays are UTM (metres), x east / y north; DEM row 0 corresponds to the
NORTHERN edge (y0 top-left corner), matching rasterio/GDAL convention.
"""
from __future__ import annotations

from dataclasses import dataclass, field as dc_field
from typing import Iterable, Sequence

import numpy as np

try:  # scipy is a hard dependency of the pipeline
    from scipy import ndimage as ndi
    from scipy.signal import argrelmin
except Exception as _exc:  # pragma: no cover - environment guard
    raise

from shapely.geometry import LineString
from shapely.strtree import STRtree


# --------------------------------------------------------------------------
@dataclass
class DuneOrientationField:
    """Multi-scale GST dune-crest orientation field (UTM metres)."""

    azimuth_deg: np.ndarray            # (H, W) axial crest azimuth, nan invalid
    coherence: np.ndarray              # (H, W) in [0, 1]
    relief_m: np.ndarray               # (H, W) local relief at chosen scale
    valid: np.ndarray                  # (H, W) bool
    wavelength_m: float | None         # dominant FFT wavelength (0.5-5 km band)
    pixel_m: float                     # pixel size (metres)
    x0: float                          # UTM x of pixel [0, 0] west edge
    y0: float                          # UTM y of pixel [0, 0] north edge
    elevation: np.ndarray | None = None  # smoothed detrended DEM (crest lines)
    scales_m: tuple = dc_field(default=(500.0, 1000.0, 2000.0, 4000.0))

    @property
    def shape(self):
        return self.azimuth_deg.shape


# -------------------------------------------------------------- axial math
def axial_diff_deg(a, b):
    """Axial (180-deg periodic) difference between two azimuths, in [0, 90]."""
    d = (float(a) - float(b)) % 180.0
    return d if d <= 90.0 else 180.0 - d


def _circ_dist(t, x):
    """Circular distance on the doubled-angle circle, radians in [0, pi]."""
    d = np.abs((np.asarray(t, float) - np.asarray(x, float)) % (2.0 * np.pi))
    return np.minimum(d, 2.0 * np.pi - d)


def axial_median_deg(angles_deg, weights=None):
    """Axial median azimuth via the doubled-angle circle.

    Exact median: minimises the weighted sum of circular distances, with
    candidate solutions taken from the (subsampled) doubled angles.  The
    doubled-angle form resolves the 180-deg axial ambiguity natively.
    """
    a = np.asarray(angles_deg, float)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return float("nan")
    w = (np.ones_like(a) if weights is None
         else np.asarray(weights, float)[np.isfinite(a)])
    if a.size != w.size:  # weights must track the finite mask
        w = np.ones_like(a)
    # cap the O(n^2) scan deterministically (even subsample)
    if a.size > 601:
        idx = np.linspace(0, a.size - 1, 601).astype(int)
        a, w = a[idx], w[idx]
    th = np.deg2rad(2.0 * a)
    # candidate median must itself be an axial data point
    cost = ((w[None, :]) * _circ_dist(th[:, None], th[None, :])).sum(axis=1)
    j = int(np.argmin(cost))
    return float(np.rad2deg(th[j]) / 2.0 % 180.0)


def _circ_mean_rad(theta, w):
    s = np.sum(w * np.exp(1j * np.asarray(theta, float)))
    return np.angle(s), np.abs(s) / max(np.sum(w), 1e-12)


def axial_modes_deg(angles_deg, weights=None, bimodal_resultant_max=0.55):
    """Axial mode azimuths (one or two) of an angle population.

    Doubled angles: a weighted circular 2-means runs when the resultant
    length falls below ``bimodal_resultant_max`` (Ewing et al. 2006:
    compound dune fields yield multiple crest-orientation populations).
    Deterministic initialisation from the most-separated pair.
    """
    a = np.asarray(angles_deg, float)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return []
    w = np.ones_like(a) if weights is None else np.asarray(weights, float)
    if w.size != a.size:
        w = np.ones_like(a)
    if a.size < 4:
        return [axial_median_deg(a, w)]
    th = np.deg2rad(2.0 * a)
    _, rbar = _circ_mean_rad(th, w)
    if rbar >= bimodal_resultant_max:
        return [axial_median_deg(a, w)]
    # deterministic init: pair with maximum weighted circular separation
    dm = _circ_dist(th[:, None], th[None, :])
    i, j = np.unravel_index(int(np.argmax(dm)), dm.shape)
    c1, c2 = th[i], th[j]
    for _ in range(24):
        d1, d2 = _circ_dist(c1, th), _circ_dist(c2, th)
        g1 = d1 <= d2
        m1, _ = _circ_mean_rad(th[g1], w[g1]) if g1.any() else (c1, 1.0)
        m2, _ = _circ_mean_rad(th[~g1], w[~g1]) if (~g1).any() else (c2, 1.0)
        if np.isclose(m1, c1, atol=1e-9) and np.isclose(m2, c2, atol=1e-9):
            break
        c1, c2 = m1, m2
    w1, w2 = float(w[g1].sum()), float(w[~g1].sum())
    wtot = w1 + w2
    # both clusters must be real populations (>= 25% of weight each)
    if w1 / wtot < 0.25 or w2 / wtot < 0.25:
        return [axial_median_deg(a, w)]
    out = [float(np.rad2deg(c1) / 2.0 % 180.0), float(np.rad2deg(c2) / 2.0 % 180.0)]
    out.sort()
    return out


# ------------------------------------------------------------- GST field
def _gaussian(img, sigma_px):
    if sigma_px <= 0:
        return img.astype(float)
    return ndi.gaussian_filter(img.astype(float), sigma=sigma_px)


def dominant_wavelength_m(dem, pixel_m, band_m=(500.0, 5000.0),
                          tile_px=256, peak_ratio_min=5.0):
    """Dominant dune wavelength from windowed 2-D FFT power (0.5-5 km band).

    Returns None when no dominant peak stands out (flat or broadband scene).
    """
    z = np.asarray(dem, float)
    z = z - np.nanmean(z)
    H, W = z.shape
    tiles = []
    if max(H, W) <= tile_px:
        tiles = [z]
    else:
        step = tile_px // 2
        for r0 in range(0, H - tile_px + 1, step):
            for c0 in range(0, W - tile_px + 1, step):
                tiles.append(z[r0:r0 + tile_px, c0:c0 + tile_px])
    if not tiles:
        tiles = [z]
    power = None
    for t in tiles:
        win = np.outer(np.hanning(t.shape[0]), np.hanning(t.shape[1]))
        spec = np.abs(np.fft.rfft2(t * win)) ** 2
        power = spec if power is None else power + spec
    if power is None or power.size < 8:
        return None
    Ht, Wt = tiles[0].shape          # all tiles share one shape
    ky = np.fft.fftfreq(power.shape[0]) / pixel_m   # rows: full axis
    kx = np.fft.rfftfreq(Wt) / pixel_m               # cols: rfft axis
    KX, KY = np.meshgrid(kx, ky)
    K = np.hypot(KX, KY)
    kmin, kmax = 1.0 / band_m[1], 1.0 / band_m[0]
    band = (K >= kmin) & (K <= kmax) & (K > 0)
    if not band.any():
        return None
    p = np.where(band, power, 0.0)
    i, j = np.unravel_index(int(np.argmax(p)), p.shape)
    peak = p[i, j]
    med = float(np.median(power[band])) + 1e-12
    if peak / med < peak_ratio_min:
        return None
    kk = K[i, j]
    if kk <= 0:
        return None
    return float(1.0 / kk)


def gradient_structure_tensor(dem, pixel_m, x0=0.0, y0=0.0,
                              sigma_g_m=45.0,
                              integration_windows_m=(500.0, 1000.0, 2000.0, 4000.0),
                              coherence_min=0.15, relief_min_m=5.0,
                              detrend_sigma_m=17500.0,
                              wavelength_band_m=(500.0, 5000.0)):
    """Multi-scale gradient structure tensor crest-orientation field.

    * detrend (sigma ~15-20 km regional surface) then smooth at sigma_g
      (DSM speckle, ~45 m);
    * gradients -> outer-product tensor J, Gaussian-integrated at each scale
      s (500/1000/2000/4000 m): outer products are immune to the phase
      sign-flip of a sinusoidal dune field;
    * per pixel keep the scale of maximum coherence; crest azimuth is the
      eigenvector of the smaller eigenvalue; coherence ((l1-l2)/(l1+l2))^2;
      relief = windowed (max-min) at the chosen scale;
    * valid = coherence >= coherence_min AND relief >= relief_min_m.
    """
    z = np.asarray(dem, float)
    H, W = z.shape
    # (a) detrend the regional surface (plane-scale trend would leak a
    # rank-1 gradient anisotropy into J and bias the crest azimuth)
    if detrend_sigma_m and detrend_sigma_m > 0:
        sig_det = detrend_sigma_m / pixel_m
        if sig_det > 4.0 * max(H, W):
            zd = z - np.nanmean(z)
        else:
            zd = z - _gaussian(z, sig_det)
    else:
        zd = z - np.nanmean(z)
    zs = _gaussian(zd, sigma_g_m / pixel_m) if sigma_g_m > 0 else zd
    # rows point SOUTH (y decreases with row index): negate the row
    # gradient to obtain the true y-north gradient, else Jxy flips sign
    # and every recovered crest azimuth rotates by 90 degrees
    g_row, gx = np.gradient(zs)
    gy = -g_row

    azimuths, coherences, reliefs = [], [], []
    for s_m in integration_windows_m:
        sig = s_m / pixel_m
        jxx = _gaussian(gx * gx, sig)
        jxy = _gaussian(gx * gy, sig)
        jyy = _gaussian(gy * gy, sig)
        tr_half = 0.5 * (jxx + jyy)
        rad = np.sqrt(np.maximum(0.25 * (jxx - jyy) ** 2 + jxy * jxy, 0.0))
        l1, l2 = tr_half + rad, tr_half - rad
        denom = np.maximum(l1 + l2, 1e-12)
        coh = ((l1 - l2) / denom) ** 2
        # eigenvector of the smaller eigenvalue l2:
        #   v = (jxy, l2 - jxx); degenerate case -> axis-safe fallback
        vx = jxy
        vy = l2 - jxx
        nrm = np.hypot(vx, vy)
        bad = nrm < 1e-9
        vx = np.where(bad, 0.0, vx)
        vy = np.where(bad, 1.0, vy)
        nrm = np.hypot(vx, vy)
        az = np.rad2deg(np.arctan2(vx / nrm, vy / nrm)) % 180.0
        win = max(int(round(2.0 * sig)) + 1, 3)
        relief = (ndi.maximum_filter(zs, size=win)
                  - ndi.minimum_filter(zs, size=win))
        azimuths.append(np.where(bad, np.nan, az))
        coherences.append(coh)
        reliefs.append(relief)
    coh_stack = np.stack(coherences)             # (S, H, W)
    best = np.argmax(coh_stack, axis=0)
    ridx, cidx = np.indices((H, W))
    azimuth = np.stack(azimuths)[best, ridx, cidx]
    coherence = coh_stack[best, ridx, cidx]
    relief = np.stack(reliefs)[best, ridx, cidx]
    valid = (np.isfinite(azimuth) & (coherence >= coherence_min)
             & (relief >= relief_min_m))
    azimuth = np.where(valid, azimuth, np.nan)
    lam = dominant_wavelength_m(zs, pixel_m, band_m=wavelength_band_m)
    return DuneOrientationField(
        azimuth_deg=azimuth, coherence=coherence, relief_m=relief,
        valid=valid, wavelength_m=lam, pixel_m=float(pixel_m),
        x0=float(x0), y0=float(y0), elevation=zs,
        scales_m=tuple(float(s) for s in integration_windows_m))


# ------------------------------------------------- candidate station stats
def resample_stations(polyline_utm, spacing_m=100.0):
    """Resample a polyline to stations at <= `spacing_m` arc distance."""
    L = float(polyline_utm.length)
    if L <= spacing_m or spacing_m <= 0:
        pts = np.asarray(polyline_utm.coords, float)
        return pts
    n = max(int(np.ceil(L / spacing_m)), 2)
    st = np.array([polyline_utm.interpolate(i * L / n).coords[0]
                   for i in range(n + 1)], float)
    return st


def _station_to_pixel(field, x, y):
    c = (x - field.x0) / field.pixel_m - 0.5
    r = (field.y0 - y) / field.pixel_m - 0.5
    return r, c


def _local_fit_azimuths(stations, window_m=150.0):
    """Local axial azimuth of the polyline, fitted over +-window_m."""
    n = len(stations)
    arc = np.concatenate([[0.0], np.cumsum(np.hypot(
        *(stations[1:] - stations[:-1]).T))])
    out = np.zeros(n)
    for i in range(n):
        sel = np.abs(arc - arc[i]) <= window_m
        if sel.sum() < 3:
            lo, hi = max(0, i - 1), min(n, i + 2)
            pts = stations[lo:hi]
        else:
            pts = stations[sel]
        d = pts - pts.mean(axis=0)
        if d.shape[0] < 2:
            out[i] = 0.0
            continue
        # PCA major axis; axial azimuth from north (y), clockwise
        _, _, vh = np.linalg.svd(d, full_matrices=False)
        v = vh[0]
        if abs(v[1]) < 1e-12 and abs(v[0]) < 1e-12:
            out[i] = 0.0
        else:
            out[i] = np.rad2deg(np.arctan2(v[0], v[1])) % 180.0
    return out


def _buffer_pixels(field, r, c, radius_m):
    rp = int(max(1, round(radius_m / field.pixel_m)))
    r0, r1 = max(0, int(r) - rp), min(field.shape[0], int(r) + rp + 1)
    c0, c1 = max(0, int(c) - rp), min(field.shape[1], int(c) + rp + 1)
    if r1 <= r0 or c1 <= c0:
        return None
    rr, cc = np.mgrid[r0:r1, c0:c1]
    mask = (rr - r) ** 2 + (cc - c) ** 2 <= rp ** 2
    if not mask.any():
        return None
    return rr[mask], cc[mask]


def station_alignment_stats(polyline_utm, field, station_spacing_m=100.0,
                            azimuth_window_m=150.0, buffer_m=300.0,
                            min_valid_buffer_fraction=0.30,
                            wavelength_m=None):
    """Per-station crest alignment statistics (design item c).

    Resamples the candidate to 100 m stations; local axial azimuth over
    +-150 m; crest-azimuth axial median in a 300 m buffer (bimodal buffers
    contribute the SMALLER axial difference over their two modes, per the
    design's bimodality rule); reports coherence-and-relief-weighted mean
    delta, aligned fractions f10/f15, axial concentration, valid coverage.
    """
    st = resample_stations(polyline_utm, station_spacing_m)
    fit_az = _local_fit_azimuths(st, azimuth_window_m)
    n = len(st)
    deltas, weights, cov_flags, med_azs = [], [], [], []
    for i in range(n):
        r, c = _station_to_pixel(field, st[i][0], st[i][1])
        if not (0 <= r < field.shape[0] and 0 <= c < field.shape[1]):
            cov_flags.append(False)
            deltas.append(np.nan)
            weights.append(0.0)
            med_azs.append(np.nan)
            continue
        bp = _buffer_pixels(field, r, c, buffer_m)
        if bp is None:
            cov_flags.append(False)
            deltas.append(np.nan)
            weights.append(0.0)
            med_azs.append(np.nan)
            continue
        br, bc = bp
        vals = field.azimuth_deg[br, bc]
        ok = field.valid[br, bc] & np.isfinite(vals)
        if ok.sum() < 8 or ok.mean() < min_valid_buffer_fraction:
            cov_flags.append(False)
            deltas.append(np.nan)
            weights.append(0.0)
            med_azs.append(np.nan)
            continue
        vv = vals[ok]
        ww = (field.coherence[br, bc][ok] * field.relief_m[br, bc][ok])
        modes = axial_modes_deg(vv, ww)
        med = axial_median_deg(vv, ww)
        d = min((axial_diff_deg(fit_az[i], m) for m in modes), default=np.nan)
        deltas.append(float(d))
        weights.append(float(np.median(field.coherence[br, bc][ok])
                             * np.median(field.relief_m[br, bc][ok])))
        cov_flags.append(True)
        med_azs.append(float(med))
    deltas = np.asarray(deltas, float)
    weights = np.maximum(np.asarray(weights, float), 0.0)
    cov = np.asarray(cov_flags, bool)
    med_azs = np.asarray(med_azs, float)
    ncov = int(cov.sum())
    if ncov == 0:
        return {"n_stations": n, "covered": 0, "coverage": 0.0,
                "mean_delta_deg": float("nan"), "f10": 0.0, "f15": 0.0,
                "aligned_length_m": 0.0, "axial_concentration": 0.0,
                "bimodal_fraction": 0.0,
                "wavelength_m": (wavelength_m or field.wavelength_m),
                "status": "NO_VALID_STATIONS"}
    dcov = deltas[cov]
    wcov = weights[cov]
    tot_w = max(float(wcov.sum()), 1e-12)
    mean_delta = float(np.sum(wcov * dcov) / tot_w)
    f10 = float(np.mean(dcov <= 10.0))
    f15 = float(np.mean(dcov <= 15.0))
    aligned_len = float(np.sum(dcov <= 10.0) * station_spacing_m)
    # axial concentration: double-angle resultant of buffer crest medians
    good = np.isfinite(med_azs[cov])
    if good.sum() >= 2:
        _, rbar = _circ_mean_rad(np.deg2rad(2.0 * med_azs[cov][good]),
                                 wcov[good])
        conc = float(rbar)
    else:
        conc = float("nan")
    # bimodal fraction: recompute modes per covered station (cheap cap)
    bf = []
    for i in np.flatnonzero(cov):
        r, c = _station_to_pixel(field, st[i][0], st[i][1])
        bp = _buffer_pixels(field, r, c, buffer_m)
        br, bc = bp
        vv = field.azimuth_deg[br, bc]
        ok = field.valid[br, bc] & np.isfinite(vv)
        if ok.sum() >= 8:
            bf.append(len(axial_modes_deg(vv[ok],
                     field.coherence[br, bc][ok] * field.relief_m[br, bc][ok])) > 1)
    bimodal_fraction = float(np.mean(bf)) if bf else float("nan")
    return {"n_stations": n, "covered": ncov,
            "coverage": round(ncov / n, 4),
            "mean_delta_deg": round(mean_delta, 2),
            "f10": round(f10, 4), "f15": round(f15, 4),
            "aligned_length_m": round(aligned_len, 1),
            "axial_concentration": round(conc, 4) if np.isfinite(conc) else None,
            "bimodal_fraction": (round(bimodal_fraction, 4)
                                 if np.isfinite(bimodal_fraction) else None),
            "wavelength_m": (wavelength_m or field.wavelength_m),
            "status": "OK"}


# ------------------------------------------------------ crest skeletonlines
def _chain_pixels(rr, cc):
    """Greedy nearest-neighbour walk over a skeleton component's pixels."""
    pts = np.column_stack([rr, cc]).astype(float)
    n = len(pts)
    if n < 2:
        return pts
    # endpoint = pixel with fewest 8-neighbours
    from scipy.spatial import cKDTree
    tree = cKDTree(pts)
    counts = np.array([len(tree.query_ball_point(p, 1.5)) for p in pts])
    start = int(np.argmin(counts))
    visited = np.zeros(n, bool)
    order = [start]
    visited[start] = True
    cur = start
    for _ in range(n - 1):
        nbrs = [j for j in tree.query_ball_point(pts[cur], 1.5)
                if not visited[j]]
        if not nbrs:
            break
        nxt = min(nbrs, key=lambda j: float(
            (pts[j][0] - pts[cur][0]) ** 2 + (pts[j][1] - pts[cur][1]) ** 2))
        visited[nxt] = True
        order.append(nxt)
        cur = nxt
    return pts[order]


def crest_skeleton_lines(field, relief_quantile=0.60, min_component_px=12,
                         min_length_m=200.0):
    """Skeletonised dune-crest polylines (UTM) from the field's elevation.

    Ridge mask = smoothed-detrended elevation >= quantile over valid dune
    pixels; skimage skeletonize thins it; connected components are chained
    into polylines.  Returns [] when the field carries no elevation.
    """
    if field.elevation is None or not field.valid.any():
        return []
    from skimage.morphology import skeletonize
    z = np.asarray(field.elevation, float)
    valid = field.valid & np.isfinite(z)
    if not valid.any():
        return []
    thr = float(np.quantile(z[valid], relief_quantile))
    mask = valid & (z >= thr)
    skel = skeletonize(mask)
    lab, nlab = ndi.label(skel, structure=np.ones((3, 3)))
    lines = []
    for k in range(1, nlab + 1):
        rr, cc = np.nonzero(lab == k)
        if len(rr) < min_component_px:
            continue
        chain = _chain_pixels(rr, cc)
        coords = [(field.x0 + (c + 0.5) * field.pixel_m,
                   field.y0 - (r + 0.5) * field.pixel_m)
                  for r, c in chain]
        line = LineString(coords)
        if line.length >= min_length_m:
            lines.append(line)
    return lines


def crest_crossing_fraction(polyline_utm, crest_lines, sweep_m=300.0,
                            neighborhood_m=2000.0):
    """Fraction of the crest lines in the candidate's sweep band crossed.

    Denominator semantics matter: an interdune candidate sweeps a narrow
    band BETWEEN two crest lines and crosses none of them, while a candidate
    crossing >30% of the crests its own corridor sweeps is corroborated as
    non-interdune (interdunes never cross crest lines).  Using a wide
    neighbourhood as denominator would make the >30% rule unreachable for
    shallow-angle candidates (a candidate 20 deg off the crest direction
    crosses only L*sin(20 deg)/lambda crests however long it is), so the
    denominator is the crests intersecting the candidate's sweep_m buffer.
    Returns None when the sweep band contains no crest line.
    """
    if not crest_lines:
        return None
    near = [ln for ln in crest_lines
            if ln.intersects(polyline_utm.buffer(float(neighborhood_m)))]
    if not near:
        return None
    band = polyline_utm.buffer(float(sweep_m))
    swept = [ln for ln in near if ln.intersects(band)]
    if not swept:
        return None
    crossed = sum(1 for ln in swept if polyline_utm.intersects(ln))
    return round(crossed / len(swept), 4)


def interdune_periodic(field, polyline_utm, wavelength_m,
                       station_spacing_m=150.0, spacing_tol=0.30,
                       min_transects=3, along_flat_max=0.35):
    """Periodicity check: does the candidate sit in a periodic corridor family?

    Two necessary conditions (a dune FIELD is always periodic, so field
    periodicity alone would reject every soft-band candidate):

    1. ACROSS periodicity -- perpendicular transects (+-1.5 wavelengths)
       through candidate stations sample the smoothed-detrended DEM;
       interdune positions (local elevation minima) recur with median
       nearest-neighbour spacing matching wavelength/2 OR wavelength
       (the design's "~wavelength/2 spacing" rule, with the full-wavelength
       geometry of successive interdunes accepted within tolerance);
    2. ALONG-CORRIDOR flatness -- an interdune candidate runs INSIDE a
       corridor that is flat along its own axis, so the std of elevation
       sampled along the candidate must be far below the mean across-dune
       relief (ratio <= along_flat_max).  A candidate that crosses the
       dunes oscillates along its length at the full dune amplitude and
       fails this test regardless of the field's periodicity.
    """
    if (field.elevation is None or not wavelength_m
            or not np.isfinite(wavelength_m) or wavelength_m <= 0):
        return None, {}
    st = resample_stations(polyline_utm, station_spacing_m)
    if len(st) < 3:
        return None, {}
    picks = np.linspace(0, len(st) - 1,
                        max(min(len(st), 7), min_transects)).astype(int)
    az = _local_fit_azimuths(st, 250.0)
    spacings = []
    periodic_transects = 0
    used = 0
    across_stds = []
    half = 1.5 * wavelength_m
    for i in picks:
        r, c = _station_to_pixel(field, st[i][0], st[i][1])
        if not (0 <= r < field.shape[0] and 0 <= c < field.shape[1]):
            continue
        perp = np.deg2rad(az[i] + 90.0)
        ux, uy = np.sin(perp), np.cos(perp)
        # sample the DEM along the perpendicular, both directions
        offs = np.arange(-half, half + field.pixel_m, field.pixel_m)
        xs = st[i][0] + offs * ux
        ys = st[i][1] + offs * uy
        rr = (field.y0 - ys) / field.pixel_m - 0.5
        cc = (xs - field.x0) / field.pixel_m - 0.5
        ri = np.round(rr).astype(int)
        ci = np.round(cc).astype(int)
        inb = ((ri >= 0) & (ri < field.shape[0])
               & (ci >= 0) & (ci < field.shape[1]))
        if inb.sum() < 8:
            continue
        prof = field.elevation[ri[inb], ci[inb]].astype(float)
        if not np.isfinite(prof).all():
            prof = np.where(np.isfinite(prof), prof, np.nanmean(prof))
        across_stds.append(float(np.std(prof)))
        order = max(int(round(wavelength_m / 2.0 / field.pixel_m)), 2)
        mins = argrelmin(prof, order=order)[0]
        used += 1
        if len(mins) >= 2:
            pos = offs[inb][mins]
            nn = np.diff(np.sort(pos))
            nn = nn[nn > 0.25 * wavelength_m]
            if nn.size:
                med = float(np.median(nn))
                spacings.append(med)
                for ratio in (0.5, 1.0):
                    if abs(med - ratio * wavelength_m) <= \
                            spacing_tol * wavelength_m:
                        periodic_transects += 1
                        break
    if used == 0:
        return None, {"transects": 0}
    # along-corridor flatness: elevation std along the candidate itself
    r_al = []
    for p in st:
        r, c = _station_to_pixel(field, p[0], p[1])
        if 0 <= r < field.shape[0] and 0 <= c < field.shape[1]:
            r_al.append(field.elevation[int(round(r)), int(round(c))])
    along_std = float(np.std(np.asarray(r_al, float))) if r_al else None
    across_std = float(np.mean(across_stds)) if across_stds else None
    ratio = (along_std / across_std if along_std is not None
             and across_std and across_std > 0 else None)
    metrics = {"transects": used,
               "periodic_transects": periodic_transects,
               "median_spacing_m": (round(float(np.median(spacings)), 1)
                                    if spacings else None),
               "along_std_m": (round(along_std, 2)
                               if along_std is not None else None),
               "across_std_m": (round(across_std, 2)
                                if across_std is not None else None),
               "along_over_across": (round(ratio, 3) if ratio is not None
                                     else None)}
    periodic_spacing = bool(
        periodic_transects >= max(1, int(round(used * 0.5))))
    flat_corridor = bool(ratio is not None and ratio <= along_flat_max)
    return (bool(periodic_spacing and flat_corridor), metrics)


__all__ = [
    "DuneOrientationField", "gradient_structure_tensor",
    "dominant_wavelength_m", "axial_diff_deg", "axial_median_deg",
    "axial_modes_deg", "resample_stations", "station_alignment_stats",
    "crest_skeleton_lines", "crest_crossing_fraction", "interdune_periodic",
]
