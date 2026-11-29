"""Radiometry helpers: linear power <-> dB and robust MAD z-scores."""
import numpy as np

EPS = 1e-12


def lin_to_db(x):
    """Linear power to decibels (10*log10)."""
    return 10.0 * np.log10(np.clip(np.asarray(x, dtype=np.float64), EPS, None))


def db_to_lin(x):
    """Decibels to linear power."""
    return 10.0 ** (np.asarray(x, dtype=np.float64) / 10.0)


def robust_zscore(x):
    """Robust spatial z-score via Median Absolute Deviation.

    Z(X) = (X - median(X)) / (1.4826 * MAD(X)); consistent with the master
    blueprint Section 2.2. A floor on the MAD keeps flat fields finite.
    """
    arr = np.asarray(x, dtype=np.float64)
    med = np.nanmedian(arr)
    mad = np.nanmedian(np.abs(arr - med))
    sigma = 1.4826 * mad
    if not np.isfinite(sigma) or sigma <= 0:
        sigma = 1e-6
    return (arr - med) / sigma
