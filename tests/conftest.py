"""Shared fixtures for the SubTerra-SAR test suite.

The NISAR granule fixture writes a local HDF5 file with the EXACT dataset
layout mandated by Section 3.2 of the master blueprint, so the byte-range
streaming reader is tested against the real on-disk structure without any
network access (and without fabricating flight data).
"""
import h5py
import numpy as np
import pytest

GRANULE_ID = "NISAR_L2_GCOV_TEST_A190"


@pytest.fixture(scope="session")
def nisar_test_granule(tmp_path_factory):
    """Local HDF5 granule with blueprint-exact LSAR GCOV paths."""
    path = tmp_path_factory.mktemp("granule") / "NISAR_L2_GCOV_TEST_A190.h5"
    rng = np.random.default_rng(7)
    nr, nc, px = 220, 300, 30.0
    x0, y_top = 400000.0, 3600000.0  # UTM zone 42N (Thar corridor)
    x = x0 + np.arange(nc) * px          # ascending easting
    y = y_top - np.arange(nr) * px       # descending northing
    mu = 10 ** (-17.5 / 10.0)
    hhhh = (mu * rng.gamma(16.0, 1.0 / 16.0, size=(nr, nc))).astype(np.float32)
    hvhv = (hhhh / 8.0).astype(np.float32)
    vvvv = (hhhh * 1.05).astype(np.float32)
    with h5py.File(path, "w") as f:
        g = f.create_group("/science/LSAR/GCOV/grids/frequencyA")
        g.create_dataset("HHHH", data=hhhh)
        g.create_dataset("HVHV", data=hvhv)
        g.create_dataset("VVVV", data=vvvv)
        g.create_dataset("xCoordinates", data=x.astype(np.float64))
        g.create_dataset("yCoordinates", data=y.astype(np.float64))
        g.create_dataset("projection", data=np.array(32642, dtype=np.int32))
        ident = f.create_group("/science/LSAR/identification")
        ident.create_dataset("granuleId", data=GRANULE_ID)
    meta = dict(nr=nr, nc=nc, px=px, x=x, y=y, hhhh=hhhh, hvhv=hvhv,
                vvvv=vvvv, epsg=32642)
    return str(path), meta
