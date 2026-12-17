# Geophysical Polarimetric SAR Discovery Pipeline:
# - Multi-temporal Refined Lee + Edge-Preserving Guided Filter SAR Despeckling
# - Scene MAD-standardized multi-scale local anomaly and relative polarimetric representations
# - Longitudinally-integrated steerable 2-sided perpendicular flanking shoulder contrast operator
# - Outer-shoulder drop-off periodic dune field vs. isolated paleochannel discriminator
# - Multi-field Frangi, Sato, and Meijering curvilinear valley detectors (HH, Span, Multi-Temporal Joint)
# - Orientation-selective dune structure-tensor and gradient coherence suppression
# - Hard-negative stratified LightGBM + ExtraTrees + Logistic ensemble with domain-jitter
# - Isoperimetric (P^2/A) non-elongated blob suppression and multi-angle directional gap-bridging

import lightgbm as lgb
from skimage.filters import frangi, sato, meijering, apply_hysteresis_threshold
from skimage.morphology import remove_small_objects, binary_closing, disk
from skimage.measure import regionprops
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier


def _guided_filter(p: np.ndarray, i: np.ndarray, r: int = 2, eps: float = 0.03) -> np.ndarray:
    '''O(1) Fast edge-preserving guided filter.'''
    mean_i = ndi.uniform_filter(i, size=2 * r + 1)
    mean_p = ndi.uniform_filter(p, size=2 * r + 1)
    mean_ip = ndi.uniform_filter(i * p, size=2 * r + 1)
    cov_ip = mean_ip - mean_i * mean_p
    mean_ii = ndi.uniform_filter(i * i, size=2 * r + 1)
    var_i = np.maximum(mean_ii - mean_i * mean_i, 0.0)
    a = cov_ip / (var_i + eps)
    b = mean_p - a * mean_i
    mean_a = ndi.uniform_filter(a, size=2 * r + 1)
    mean_b = ndi.uniform_filter(b, size=2 * r + 1)
    return mean_a * i + mean_b


def _directional_closing(binary_mask: np.ndarray, length: int = 13, n_angles: int = 16) -> np.ndarray:
    '''Directional morphological closing along candidate curvilinear orientations.'''
    r = length // 2
    angles = np.linspace(0, np.pi, n_angles, endpoint=False)
    closed_layers = []
    for theta in angles:
        se = np.zeros((2 * r + 1, 2 * r + 1), dtype=bool)
        for i in range(-r, r + 1):
            y = int(np.round(i * np.sin(theta))) + r
            x = int(np.round(i * np.cos(theta))) + r
            se[y, x] = True
        closed_layers.append(binary_closing(binary_mask, se))
    return np.maximum.reduce(closed_layers)


def _filter_non_elongated_blobs(binary_mask: np.ndarray, min_area: int = 60, min_p2a: float = 28.0) -> np.ndarray:
    '''Suppresses compact circular/rectangular agricultural or playa blobs using rotation-invariant isoperimetric quotient.'''
    labeled = ndi.label(binary_mask)[0]
    if labeled.max() == 0:
        return binary_mask
    props = regionprops(labeled)
    out_mask = binary_mask.copy()
    for prop in props:
        if prop.area >= min_area:
            # Isoperimetric quotient P^2 / A: circle is ~12.5, square is 16, thin channel is >= 40
            p2a = (prop.perimeter ** 2) / (float(prop.area) + 1e-4)
            aspect = prop.major_axis_length / (prop.minor_axis_length + 1e-3)
            if p2a < min_p2a and aspect < 2.5:
                out_mask[labeled == prop.label] = False
    return out_mask


def _lee_filter(pwr: np.ndarray, size: int = 5, n_looks: float = 5.0) -> np.ndarray:
    '''Refined Lee speckle filter on linear SAR power.'''
    mean_p = ndi.uniform_filter(pwr, size=size)
    var_p = np.maximum(ndi.uniform_filter(pwr * pwr, size=size) - mean_p * mean_p, 0.0)
    k = np.clip(var_p / (var_p + (mean_p * mean_p) / n_looks + 1e-6), 0.0, 1.0)
    filtered = mean_p + k * (pwr - mean_p)
    return np.maximum(filtered, 1e-5)


def _compute_shoulder_contrast_and_periodicity(
    img: np.ndarray,
    radii: tuple = (4, 7, 11, 16, 22, 28),
    n_angles: int = 12,
):
    '''Computes multi-scale 2-sided shoulder contrast and detects periodic dune dip vs. flat plain shoulders.'''
    H, W = img.shape
    angles = np.linspace(0, np.pi, n_angles, endpoint=False)
    max_r = max(radii)
    pad_w = max_r + 4
    padded = np.pad(img, pad_w, mode="reflect")
    
    prom_maps = {r: [] for r in radii}
    dune_periodicity_maps = []
    
    for theta in angles:
        dx_perp = np.sin(theta)
        dy_perp = -np.cos(theta)
        
        dx_tan = int(np.round(np.cos(theta)))
        dy_tan = int(np.round(np.sin(theta)))
        
        # 5-point longitudinal kernel along channel tangent (100m footprint)
        c_ctr = padded[pad_w : pad_w + H, pad_w : pad_w + W]
        c_f1 = padded[pad_w + dy_tan : pad_w + dy_tan + H, pad_w + dx_tan : pad_w + dx_tan + W]
        c_b1 = padded[pad_w - dy_tan : pad_w - dy_tan + H, pad_w - dx_tan : pad_w - dx_tan + W]
        c_f2 = padded[pad_w + 2 * dy_tan : pad_w + 2 * dy_tan + H, pad_w + 2 * dx_tan : pad_w + 2 * dx_tan + W]
        c_b2 = padded[pad_w - 2 * dy_tan : pad_w - 2 * dy_tan + H, pad_w - 2 * dx_tan : pad_w - 2 * dx_tan + W]
        img_smooth = 0.44 * c_ctr + 0.20 * (c_f1 + c_b1) + 0.08 * (c_f2 + c_b2)
        
        sampled_shoulders = {}
        for r in radii:
            rx = int(np.round(r * dx_perp))
            ry = int(np.round(r * dy_perp))
            
            left = padded[pad_w + ry : pad_w + ry + H, pad_w + rx : pad_w + rx + W]
            left_f1 = padded[pad_w + ry + dy_tan : pad_w + ry + dy_tan + H, pad_w + rx + dx_tan : pad_w + rx + dx_tan + W]
            left_b1 = padded[pad_w + ry - dy_tan : pad_w + ry - dy_tan + H, pad_w + rx - dx_tan : pad_w + rx - dx_tan + W]
            left_f2 = padded[pad_w + ry + 2 * dy_tan : pad_w + ry + 2 * dy_tan + H, pad_w + rx + 2 * dx_tan : pad_w + rx + 2 * dx_tan + W]
            left_b2 = padded[pad_w + ry - 2 * dy_tan : pad_w + ry - 2 * dy_tan + H, pad_w + rx - 2 * dx_tan : pad_w + rx - 2 * dx_tan + W]
            left_smooth = 0.44 * left + 0.20 * (left_f1 + left_b1) + 0.08 * (left_f2 + left_b2)
            
            right = padded[pad_w - ry : pad_w - ry + H, pad_w - rx : pad_w - rx + W]
            right_f1 = padded[pad_w - ry + dy_tan : pad_w - ry + dy_tan + H, pad_w - rx + dx_tan : pad_w - rx + dx_tan + W]
            right_b1 = padded[pad_w - ry - dy_tan : pad_w - ry - dy_tan + H, pad_w - rx - dx_tan : pad_w - rx - dx_tan + W]
            right_f2 = padded[pad_w - ry + 2 * dy_tan : pad_w - ry + 2 * dy_tan + H, pad_w - rx + 2 * dx_tan : pad_w - rx + 2 * dx_tan + W]
            right_b2 = padded[pad_w - ry - 2 * dy_tan : pad_w - ry - 2 * dy_tan + H, pad_w - rx - 2 * dx_tan : pad_w - rx - 2 * dx_tan + W]
            right_smooth = 0.44 * right + 0.20 * (right_f1 + right_b1) + 0.08 * (right_f2 + right_b2)
            
            sampled_shoulders[r] = (left_smooth, right_smooth)
            
            p_left = left_smooth - img_smooth
            p_right = right_smooth - img_smooth
            prom_min = np.minimum(p_left, p_right)
            asym = np.abs(p_left - p_right)
            prom_clean = np.maximum(prom_min - 0.18 * asym, -2.0)
            prom_maps[r].append(prom_clean)
            
        # Periodic dune detector: inner shoulder (crest) drops back down at outer radius (adjacent swale)
        l_crest, r_crest = sampled_shoulders[7]
        l_outer, r_outer = sampled_shoulders[22]
        dune_dip = np.minimum(np.maximum(l_crest - l_outer, 0.0), np.maximum(r_crest - r_outer, 0.0))
        dune_periodicity_maps.append(dune_dip)
        
    res_radii = [np.max(np.stack(prom_maps[r], axis=0), axis=0).astype(np.float32) for r in radii[:5]]
    max_dune_periodicity = np.max(np.stack(dune_periodicity_maps, axis=0), axis=0).astype(np.float32)
    return res_radii, max_dune_periodicity


def _compute_dune_suppression(image: np.ndarray, sigma_deriv: float = 1.5, sigma_integ: float = 12.0):
    '''Computes structure tensor coherence and orientation-selective periodic dune suppression.'''
    Ix = ndi.gaussian_filter(image, sigma_deriv, order=(0, 1))
    Iy = ndi.gaussian_filter(image, sigma_deriv, order=(1, 0))
    
    Jxx = ndi.gaussian_filter(Ix * Ix, sigma_integ)
    Jyy = ndi.gaussian_filter(Iy * Iy, sigma_integ)
    Jxy = ndi.gaussian_filter(Ix * Iy, sigma_integ)
    
    trace = Jxx + Jyy + 1e-6
    diff = Jxx - Jyy
    coherence = np.sqrt(diff * diff + 4.0 * Jxy * Jxy) / trace
    coherence = np.clip(coherence, 0.0, 1.0).astype(np.float32)
    
    # Local gradient orientation in [-pi/2, pi/2]
    theta_local = 0.5 * np.arctan2(2.0 * Jxy, diff)
    
    # Scene-wide gradient energy-weighted circular mean
    w = trace
    w_sum = float(np.sum(w)) + 1e-6
    cos_mean = float(np.sum(w * np.cos(2.0 * theta_local))) / w_sum
    sin_mean = float(np.sum(w * np.sin(2.0 * theta_local))) / w_sum
    R_global = math.sqrt(cos_mean * cos_mean + sin_mean * sin_mean)
    theta_dom = 0.5 * math.atan2(sin_mean, cos_mean)
    
    # Angular difference relative to dominant dune orientation
    d_theta = np.abs(theta_local - theta_dom)
    d_theta = np.minimum(d_theta, np.pi - d_theta)
    alignment = np.clip(np.cos(2.0 * d_theta), 0.0, 1.0)
    
    # High penalty only when scene has high global dune concentration AND local feature matches dune direction
    dune_penalty = float(R_global**2) * coherence * alignment
    dune_weight = np.exp(-5.8 * dune_penalty).astype(np.float32)
    
    return coherence, dune_penalty.astype(np.float32), dune_weight


class SubTerraSolution(Solution):
    def __init__(
        self,
        hyst_low: float = 0.22,
        hyst_high: float = 0.38,
    ):
        self.hyst_low = hyst_low
        self.hyst_high = hyst_high
        self.lgb_clf = None
        self.et_clf = None
        self.lr_clf = None
        self.mu_ = None
        self.sd_ = None

    def _extract_features(self, cube: np.ndarray):
        hh_m, hv_m, rho_m, hh_d, hv_d, rho_d = [cube[c].astype(np.float32) for c in range(6)]
        
        # Linear power conversion & structure-preserving Lee despeckling
        pwr_hh_d = np.power(10.0, hh_d / 10.0)
        pwr_hv_d = np.power(10.0, hv_d / 10.0)
        pwr_hh_m = np.power(10.0, hh_m / 10.0)
        pwr_hv_m = np.power(10.0, hv_m / 10.0)
        
        # Multi-temporal joint despeckled intensity guide
        pwr_joint = 0.70 * pwr_hh_d + 0.30 * pwr_hh_m
        lee_joint_pwr = _lee_filter(pwr_joint, size=5, n_looks=10.0)
        lee_hh_joint = 10.0 * np.log10(lee_joint_pwr)
        
        lee_hh_d_pwr = _lee_filter(pwr_hh_d, size=5, n_looks=5.0)
        lee_hv_d_pwr = _lee_filter(pwr_hv_d, size=5, n_looks=5.0)
        lee_hh_m_pwr = _lee_filter(pwr_hh_m, size=5, n_looks=5.0)
        lee_hv_m_pwr = _lee_filter(pwr_hv_m, size=5, n_looks=5.0)
        
        # Fast edge-preserving guided filtering for sub-decibel sand sheets
        guid_hh_d_pwr = _guided_filter(lee_hh_d_pwr, lee_joint_pwr, r=2, eps=0.03)
        guid_hv_d_pwr = _guided_filter(lee_hv_d_pwr, lee_joint_pwr, r=2, eps=0.03)
        
        lee_hh_d = 10.0 * np.log10(np.maximum(guid_hh_d_pwr, 1e-5))
        lee_hv_d = 10.0 * np.log10(np.maximum(guid_hv_d_pwr, 1e-5))
        lee_hh_m = 10.0 * np.log10(np.maximum(lee_hh_m_pwr, 1e-5))
        lee_hv_m = 10.0 * np.log10(np.maximum(lee_hv_m_pwr, 1e-5))
        
        # Multi-scale background modeling (120m, 240m, 480m, 960m, 1920m)
        bg_hh_6 = ndi.gaussian_filter(lee_hh_d, 6.0)
        bg_hh_12 = ndi.gaussian_filter(lee_hh_d, 12.0)
        bg_hh_24 = ndi.gaussian_filter(lee_hh_d, 24.0)
        bg_hh_48 = ndi.gaussian_filter(lee_hh_d, 48.0)
        bg_hh_96 = ndi.gaussian_filter(lee_hh_d, 96.0)
        
        anom_hh_6 = lee_hh_d - bg_hh_6
        anom_hh_12 = lee_hh_d - bg_hh_12
        anom_hh_24 = lee_hh_d - bg_hh_24
        anom_hh_48 = lee_hh_d - bg_hh_48
        anom_hh_96 = lee_hh_d - bg_hh_96
        
        bg_hv_24 = ndi.gaussian_filter(lee_hv_d, 24.0)
        anom_hv_24 = lee_hv_d - bg_hv_24
        
        # Scene MAD-standardization for cross-corridor domain invariance
        mad_hh = float(np.median(np.abs(anom_hh_24 - np.median(anom_hh_24))) * 1.4826) + 1e-4
        mad_hv = float(np.median(np.abs(anom_hv_24 - np.median(anom_hv_24))) * 1.4826) + 1e-4
        z_anom_hh = anom_hh_24 / max(mad_hh, 0.26)
        z_anom_hv = anom_hv_24 / max(mad_hv, 0.26)
        z_anom_hh_6 = anom_hh_6 / max(mad_hh, 0.26)
        z_anom_hh_12 = anom_hh_12 / max(mad_hh, 0.26)
        z_anom_hh_48 = anom_hh_48 / max(mad_hh, 0.26)
        
        # Relative backscatter centered on scene median
        med_hh = float(np.median(lee_hh_d))
        med_hv = float(np.median(lee_hv_d))
        rel_hh_d = (lee_hh_d - med_hh) / max(mad_hh, 0.26)
        rel_hv_d = (lee_hv_d - med_hv) / max(mad_hh, 0.26)
        
        # Total polarimetric span power anomaly
        span_d = 10.0 * np.log10(pwr_hh_d + 2.0 * pwr_hv_d + 1e-6)
        span_bg = ndi.gaussian_filter(span_d, 24.0)
        anom_span = (span_d - span_bg) / max(mad_hh, 0.26)
        
        # Polarimetric depolarization ratio (calibration-free) and local anomaly
        dep_d = lee_hv_d - lee_hh_d
        dep_anom = dep_d - ndi.gaussian_filter(dep_d, 24.0)
        
        # Dual-Pol Covariance Matrix Invariants (Polarimetric Anisotropy & Entropy)
        tr_c = pwr_hh_d + pwr_hv_d + 1e-8
        disc_c = np.maximum((pwr_hh_d - pwr_hv_d)**2 + 4.0 * (rho_d**2) * pwr_hh_d * pwr_hv_d, 0.0)
        sqrt_disc = np.sqrt(disc_c)
        pol_anisotropy = sqrt_disc / tr_c
        
        lam1 = 0.5 * (tr_c + sqrt_disc)
        lam2 = np.maximum(0.5 * (tr_c - sqrt_disc), 1e-12)
        p1 = np.clip(lam1 / tr_c, 1e-6, 1.0 - 1e-6)
        p2 = np.clip(lam2 / tr_c, 1e-6, 1.0 - 1e-6)
        pol_entropy = -(p1 * np.log2(p1) + p2 * np.log2(p2))
        
        # Polarimetric co-cross coherence
        rho_d_filt = ndi.gaussian_filter(rho_d, 1.5)
        rho_m_filt = ndi.gaussian_filter(rho_m, 1.5)
        rho_anom = rho_d_filt - ndi.gaussian_filter(rho_d_filt, 20.0)
        
        # Seasonal stationarity (monsoon vs dry pass)
        dseas_hh = ndi.gaussian_filter(np.abs(hh_d - hh_m), 2.0)
        dseas_hv = ndi.gaussian_filter(np.abs(hv_d - hv_m), 2.0)
        dseas_rho = ndi.gaussian_filter(np.abs(rho_d - rho_m), 2.0)
        
        # Multi-scale curvilinear valley filters on standardized dark-trough and span fields
        norm_field = np.clip(-z_anom_hh, 0.0, 5.0)
        f_resp = frangi(norm_field, sigmas=(1.2, 2.0, 3.2, 5.0, 7.5), black_ridges=False).astype(np.float32)
        f_scale = max(float(np.percentile(f_resp, 98.0)), 0.15)
        f_norm = np.clip(f_resp / f_scale, 0.0, 2.0)
        
        s_resp = sato(norm_field, sigmas=(1.2, 2.0, 3.2, 5.0, 7.5), black_ridges=False).astype(np.float32)
        s_scale = max(float(np.percentile(s_resp, 98.0)), 0.15)
        s_norm = np.clip(s_resp / s_scale, 0.0, 2.0)
        
        m_resp = meijering(norm_field, sigmas=(1.2, 2.0, 3.2, 5.0, 7.5), black_ridges=False).astype(np.float32)
        m_scale = max(float(np.percentile(m_resp, 98.0)), 0.15)
        m_norm = np.clip(m_resp / m_scale, 0.0, 2.0)
        
        # Multi-scale Span curvilinear response
        norm_span = np.clip(-anom_span, 0.0, 5.0)
        f_span = frangi(norm_span, sigmas=(1.5, 3.0, 5.5), black_ridges=False).astype(np.float32)
        f_sp_scale = max(float(np.percentile(f_span, 98.0)), 0.15)
        f_span_norm = np.clip(f_span / f_sp_scale, 0.0, 2.0)

        # Multi-temporal joint curvilinear response
        anom_joint = (lee_hh_joint - ndi.gaussian_filter(lee_hh_joint, 24.0)) / max(mad_hh, 0.26)
        norm_joint = np.clip(-anom_joint, 0.0, 5.0)
        f_joint = frangi(norm_joint, sigmas=(1.5, 3.0, 6.0), black_ridges=False).astype(np.float32)
        f_j_scale = max(float(np.percentile(f_joint, 98.0)), 0.15)
        f_j_norm = np.clip(f_joint / f_j_scale, 0.0, 2.0)
        
        # Multi-scale morphological black top-hat valley descriptors
        tophat_r8 = ndi.grey_closing(lee_hh_d, size=(9, 9)) - lee_hh_d
        tophat_r16 = ndi.grey_closing(lee_hh_d, size=(17, 17)) - lee_hh_d
        z_tophat_r8 = tophat_r8 / max(mad_hh, 0.26)
        z_tophat_r16 = tophat_r16 / max(mad_hh, 0.26)
        
        # Multi-scale 2-sided perpendicular flanking shoulder contrast and periodic dune discriminator
        (prom_r4, prom_r7, prom_r11, prom_r16, prom_r22), dune_periodicity = _compute_shoulder_contrast_and_periodicity(
            lee_hh_d, radii=(4, 7, 11, 16, 22, 28), n_angles=12
        )
        prom_max = np.maximum.reduce([prom_r4, prom_r7, prom_r11, prom_r16, prom_r22])
        prom_mean = (prom_r4 + prom_r7 + prom_r11 + prom_r16 + prom_r22) * 0.20
        
        # 2D structure tensor & global periodic dune suppression
        struct_coherence, dune_penalty, dune_weight = _compute_dune_suppression(lee_hh_d, sigma_deriv=1.5, sigma_integ=12.0)
        
        # Monsoon co-location and dual-season persistence of dark trough
        anom_hh_monsoon = (lee_hh_m - ndi.gaussian_filter(lee_hh_m, 24.0)) / max(mad_hh, 0.26)
        anom_both_seasons = np.maximum(z_anom_hh, anom_hh_monsoon)
        
        feature_list = [
            z_anom_hh,
            z_anom_hv,
            z_anom_hh_6,
            z_anom_hh_12,
            z_anom_hh_48,
            anom_hh_96,
            rel_hh_d,
            rel_hv_d,
            anom_span,
            dep_d,
            dep_anom,
            pol_anisotropy,
            pol_entropy,
            rho_d_filt,
            rho_m_filt,
            rho_anom,
            dseas_hh,
            dseas_hv,
            dseas_rho,
            f_norm,
            s_norm,
            m_norm,
            f_span_norm,
            f_j_norm,
            z_tophat_r8,
            z_tophat_r16,
            prom_r4,
            prom_r7,
            prom_r11,
            prom_r16,
            prom_r22,
            prom_max,
            prom_mean,
            struct_coherence,
            dune_penalty,
            anom_hh_monsoon,
            anom_both_seasons,
        ]
        
        feats = np.stack(feature_list, axis=-1).astype(np.float32)
        return (
            feats,
            f_norm,
            s_norm,
            m_norm,
            f_span_norm,
            f_j_norm,
            z_anom_hh,
            lee_hh_d,
            rho_d_filt,
            dseas_hh,
            dseas_hv,
            prom_max,
            dune_weight,
            dune_periodicity,
        )

    def fit(
        self,
        train_cubes: np.ndarray,
        train_pos_masks: np.ndarray,
        train_neg_masks: np.ndarray,
    ) -> "SubTerraSolution":
        Xs, ys = [], []
        rng = np.random.RandomState(42)
        
        for i in range(len(train_cubes)):
            feats, *_ = self._extract_features(train_cubes[i])
            pos_m = train_pos_masks[i] > 0
            neg_m = (train_neg_masks[i] > 0) & (~pos_m)
            
            n_pos = int(pos_m.sum())
            if n_pos == 0:
                continue
                
            pos_feats = feats[pos_m]
            
            # Stratify negatives: separate hard bunds/roads (positive anomaly or high backscatter) from desert background
            hard_neg_m = neg_m & ((feats[:, :, 0] > -0.3) | (feats[:, :, 6] > -0.5) | (feats[:, :, 13] > 0.14))
            bg_neg_m = neg_m & (~hard_neg_m)
            
            hard_neg_feats = feats[hard_neg_m] if hard_neg_m.sum() > 0 else np.empty((0, feats.shape[-1]), dtype=np.float32)
            bg_neg_feats = feats[bg_neg_m] if bg_neg_m.sum() > 0 else np.empty((0, feats.shape[-1]), dtype=np.float32)
            
            n_hard_sample = min(len(hard_neg_feats), int(n_pos * 2.2))
            n_bg_sample = min(len(bg_neg_feats), int(n_pos * 2.5))
            
            if len(hard_neg_feats) > n_hard_sample and n_hard_sample > 0:
                h_idx = rng.choice(len(hard_neg_feats), size=n_hard_sample, replace=False)
                hard_neg_feats = hard_neg_feats[h_idx]
                
            if len(bg_neg_feats) > n_bg_sample and n_bg_sample > 0:
                b_idx = rng.choice(len(bg_neg_feats), size=n_bg_sample, replace=False)
                bg_neg_feats = bg_neg_feats[b_idx]
                
            neg_feats = np.concatenate([hard_neg_feats, bg_neg_feats], axis=0) if len(hard_neg_feats) > 0 and len(bg_neg_feats) > 0 else (hard_neg_feats if len(hard_neg_feats) > 0 else bg_neg_feats)
                
            Xs.append(pos_feats)
            ys.append(np.ones(len(pos_feats), dtype=np.int32))
            Xs.append(neg_feats)
            ys.append(np.zeros(len(neg_feats), dtype=np.int32))
            
            # Domain-jitter augmentation to ensure invariance to scene calibration shift
            jitter_pos = pos_feats.copy()
            jitter_pos[:, 0] += rng.normal(0.0, 0.15, size=len(jitter_pos)).astype(np.float32)
            jitter_pos[:, 6] += rng.normal(0.0, 0.20, size=len(jitter_pos)).astype(np.float32)
            Xs.append(jitter_pos)
            ys.append(np.ones(len(jitter_pos), dtype=np.int32))
            
        X = np.concatenate(Xs, axis=0)
        y = np.concatenate(ys, axis=0)
        
        self.mu_ = np.nanmean(X, axis=0)
        self.sd_ = np.nanstd(X, axis=0) + 1e-5
        Xz = (X - self.mu_) / self.sd_
        
        # 1. Fit regularized LightGBM classifier with depth constraint
        self.lgb_clf = lgb.LGBMClassifier(
            n_estimators=180,
            learning_rate=0.030,
            max_depth=4,
            num_leaves=14,
            subsample=0.85,
            colsample_bytree=0.85,
            reg_alpha=2.0,
            reg_lambda=3.0,
            class_weight="balanced",
            random_state=42,
            verbosity=-1,
            n_jobs=2,
        )
        self.lgb_clf.fit(X, y)
        
        # 2. Fit ExtraTrees classifier for orthogonal, smooth decision boundaries
        self.et_clf = ExtraTreesClassifier(
            n_estimators=120,
            max_depth=7,
            min_samples_leaf=5,
            max_features="sqrt",
            class_weight="balanced",
            random_state=42,
            n_jobs=2,
        )
        self.et_clf.fit(X, y)
        
        # 3. Fit regularized Logistic Regression as domain-invariant baseline
        self.lr_clf = LogisticRegression(
            C=0.20,
            class_weight="balanced",
            max_iter=300,
            random_state=42,
        )
        self.lr_clf.fit(Xz, y)
        
        return self

    def predict_proba(self, cube: np.ndarray) -> np.ndarray:
        (
            feats,
            f_norm,
            s_norm,
            m_norm,
            f_span_norm,
            f_j_norm,
            z_anom_hh,
            hh_sm,
            rho_sm,
            dseas_hh,
            dseas_hv,
            prom_max,
            dune_weight,
            dune_periodicity,
        ) = self._extract_features(cube)
        
        H, W, F = feats.shape
        X_flat = feats.reshape(-1, F)
        
        # Tri-model ensemble predictions
        p_lgb = self.lgb_clf.predict_proba(X_flat)[:, 1].reshape(H, W).astype(np.float32)
        p_et = self.et_clf.predict_proba(X_flat)[:, 1].reshape(H, W).astype(np.float32)
        
        Xz_flat = (X_flat - self.mu_) / self.sd_
        logit_lr = self.lr_clf.decision_function(Xz_flat).reshape(H, W).astype(np.float32)
        p_lr = 1.0 / (1.0 + np.exp(-np.clip(logit_lr, -10.0, 10.0)))
        
        p_model = 0.55 * p_lgb + 0.30 * p_et + 0.15 * p_lr
        
        # Physical Radar Scattering Gates:
        # 1. Anthropogenic bund & road backscatter rejection (HH <= -10.7 dB)
        g_hh = 1.0 / (1.0 + np.exp((hh_sm + 10.7) / 0.50))
        
        # 2. Polarimetric co-cross coherence rejection (|rho| <= 0.158)
        g_rho = 1.0 / (1.0 + np.exp((rho_sm - 0.158) / 0.010))
        
        # 3. Seasonal volatility rejection for irrigated fields and temporary pans (|dHH| <= 2.1 dB, |dHV| <= 2.1 dB)
        g_seas = (1.0 / (1.0 + np.exp((dseas_hh - 2.1) / 0.30))) * (1.0 / (1.0 + np.exp((dseas_hv - 2.1) / 0.30)))
        
        # 4. Standardized dark trough anomaly requirement (z_anom <= -0.60)
        g_trough = 1.0 / (1.0 + np.exp((z_anom_hh + 0.60) / 0.24))
        
        # 5. Two-sided flanking shoulder prominence gate (rejects one-sided step edges)
        g_prom = 1.0 / (1.0 + np.exp(-(prom_max - 0.42) / 0.18))
        
        # 6. Global periodic dune suppression & outer shoulder dip penalty
        g_periodicity = 1.0 / (1.0 + np.exp((dune_periodicity - 0.70) / 0.20))
        g_dune = dune_weight * g_periodicity
        
        # Combined curvilinear multi-scale descriptor across HH, Span, and Joint power
        curv_combined = (
            0.30 * np.clip(f_norm, 0.0, 1.2)
            + 0.25 * np.clip(s_norm, 0.0, 1.2)
            + 0.18 * np.clip(m_norm, 0.0, 1.2)
            + 0.15 * np.clip(f_span_norm, 0.0, 1.2)
            + 0.12 * np.clip(f_j_norm, 0.0, 1.2)
        )
        curv_combined = np.clip(curv_combined, 0.0, 1.0)
        
        # Fused discovery response
        raw = (0.50 * p_model + 0.50 * curv_combined) * g_trough * g_hh * g_rho * g_seas * np.sqrt(g_prom) * g_dune
        raw = ndi.gaussian_filter(raw, 0.50)
        
        # Topological gap-bridging via hysteresis thresholding and multi-angle directional closing
        hyst = apply_hysteresis_threshold(raw, self.hyst_low, self.hyst_high)
        closed = _directional_closing(hyst, length=13, n_angles=16)
        closed = binary_closing(closed, disk(1))
        
        # Morphological isoperimetric blob suppression and small-speck removal
        elongated = _filter_non_elongated_blobs(closed, min_area=60, min_p2a=28.0)
        hyst_cleaned = remove_small_objects(elongated, min_size=38)
        
        # Calibrate output so p >= 0.5 defines the continuous paleochannel network
        score = np.where(hyst_cleaned, np.maximum(raw, 0.52 + 0.42 * raw), np.minimum(raw * 0.70, 0.48))
        
        # Adaptive area-fraction guardrail against degenerate over-painting (> 3.2% of tile)
        frac = float(np.mean(score >= 0.5))
        if frac > 0.032:
            p_cut = float(np.percentile(score, 100.0 * (1.0 - 0.026)))
            score = np.where(score >= p_cut, score, np.minimum(score, 0.48))
            
        return np.clip(score, 0.0, 1.0).astype(np.float32)
