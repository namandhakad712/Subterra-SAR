"""Compact-pol (CRNA) NISAR GCOV reader tests -- TDD.

Round-6 live discovery (state/bhoonidhi_sband_round.json, Actions run
46435088087): Bhoonidhi NISAR_S2_*_CRNA compact-pol products carry the
covariance terms RHRH / RHRV / RVRV -- NOT the HHHH / HVHV grids the reader
required, so same-pass L+S granules (S2 033/034_164_D_075 CRNA) failed
extraction with FileNotFoundError after a full 12.6 GB download. The
h5_tree_sample in that round record maps the real dataset layout; these
tests pin the reader to it. Compact-pol co-pol RHRH maps onto the HH key
(approximation, recorded as pol_mode="compact"), RHRV onto HV, RVRV onto VV.
"""
import h5py
import numpy as np
import pytest

from subterra_sar.ingest.asf_stream import NisarGcovReader

CRNA_GRANULE_ID = "NISAR_S2_PR_GCOV_033_164_D_075_3700_CRNA_TEST"


@pytest.fixture(scope="module")
def crna_test_granule(tmp_path_factory):
    """S-band compact-pol HDF5 granule with the CRNA layout verified live:
    grids/frequencyA has RHRH/RHRV/RVRV + coordinates; NO HHHH/HVHV/VVVV."""
    nr, nc, px = 180, 240, 10.0
    x0, y_top = 400000.0, 3600000.0
    rng = np.random.default_rng(23)
    x = x0 + np.arange(nc) * px
    y = y_top - np.arange(nr) * px
    mu = 10 ** (-19.0 / 10.0)
    rhrh = (mu * rng.gamma(16.0, 1.0 / 16.0, size=(nr, nc))).astype(np.float32)
    rhrv = (rhrh / 10.0).astype(np.float32)
    rvrv = (rhrh * 1.02).astype(np.float32)
    path = tmp_path_factory.mktemp("crna") / f"{CRNA_GRANULE_ID}.h5"
    with h5py.File(path, "w") as f:
        g = f.create_group("/science/SSAR/GCOV/grids/frequencyA")
        g.create_dataset("RHRH", data=rhrh)
        g.create_dataset("RHRV", data=rhrv)
        g.create_dataset("RVRV", data=rvrv)
        g.create_dataset("xCoordinates", data=x.astype(np.float64))
        g.create_dataset("yCoordinates", data=y.astype(np.float64))
        g.create_dataset("projection", data=np.array(32642, dtype=np.int32))
        ident = f.create_group("/science/SSAR/identification")
        ident.create_dataset("granuleId", data=CRNA_GRANULE_ID)
    return str(path), dict(nr=nr, nc=nc, px=px, x=x, y=y, rhrh=rhrh,
                           rhrv=rhrv, rvrv=rvrv)


@pytest.fixture(scope="module")
def s_fullpol_granule(tmp_path_factory):
    """S-band full-pol (HHHH/HVHV) granule: must keep working unchanged."""
    nr, nc, px = 120, 160, 10.0
    x0, y_top = 400000.0, 3600000.0
    rng = np.random.default_rng(29)
    x = x0 + np.arange(nc) * px
    y = y_top - np.arange(nr) * px
    mu = 10 ** (-19.0 / 10.0)
    hhhh = (mu * rng.gamma(16.0, 1.0 / 16.0, size=(nr, nc))).astype(np.float32)
    hvhv = (hhhh / 10.0).astype(np.float32)
    path = tmp_path_factory.mktemp("sfull") / "NISAR_S2_UR_GCOV_DHNA_TEST.h5"
    with h5py.File(path, "w") as f:
        g = f.create_group("/science/SSAR/GCOV/grids/frequencyA")
        g.create_dataset("HHHH", data=hhhh)
        g.create_dataset("HVHV", data=hvhv)
        g.create_dataset("xCoordinates", data=x.astype(np.float64))
        g.create_dataset("yCoordinates", data=y.astype(np.float64))
        g.create_dataset("projection", data=np.array(32642, dtype=np.int32))
        ident = f.create_group("/science/SSAR/identification")
        ident.create_dataset("granuleId", data="NISAR_S2_UR_GCOV_DHNA_TEST")
    return str(path), dict(nr=nr, nc=nc, px=px, x=x, y=y, hhhh=hhhh, hvhv=hvhv)


def test_crna_reader_opens_compact_pol(crna_test_granule):
    path, meta = crna_test_granule
    reader = NisarGcovReader.open_file(path, band="S")
    assert reader.pol_mode == "compact"
    assert reader.granule_id == CRNA_GRANULE_ID
    assert reader.epsg == 32642
    assert reader.shape == (meta["nr"], meta["nc"])
    reader.close()


def test_crna_reader_maps_compact_terms_onto_pol_keys(crna_test_granule):
    """HH <- RHRH, HV <- RHRV, VV <- RVRV (compact-pol covariance terms)."""
    path, meta = crna_test_granule
    reader = NisarGcovReader.open_file(path, band="S")
    data = reader.read_bbox((0.0, 0.0, 9e9, 9e9))
    assert np.allclose(data["HH"], meta["rhrh"], rtol=1e-6)
    assert np.allclose(data["HV"], meta["rhrv"], rtol=1e-6)
    assert np.allclose(data["VV"], meta["rvrv"], rtol=1e-6)
    reader.close()


def test_crna_reader_bbox_slice_exact_pixels(crna_test_granule):
    path, meta = crna_test_granule
    x, y, px = meta["x"], meta["y"], meta["px"]
    r0, r1, c0, c1 = 20, 90, 30, 200
    bbox = (x[c0] - px / 2 + 0.01, y[r1 - 1] - px / 2 + 0.01,
            x[c1 - 1] + px / 2 - 0.01, y[r0] + px / 2 - 0.01)
    reader = NisarGcovReader.open_file(path, band="S")
    data = reader.read_bbox(bbox)
    assert data["HH"].shape == (r1 - r0, c1 - c0)
    assert np.allclose(data["HH"], meta["rhrh"][r0:r1, c0:c1], rtol=1e-6)
    reader.close()


def test_s_full_pol_still_opens_as_full(s_fullpol_granule):
    path, meta = s_fullpol_granule
    reader = NisarGcovReader.open_file(path, band="S")
    assert reader.pol_mode == "full"
    data = reader.read_bbox((0.0, 0.0, 9e9, 9e9))
    assert np.allclose(data["HH"], meta["hhhh"], rtol=1e-6)
    assert "VV" not in data          # VVVV absent in this granule
    reader.close()


def test_missing_both_layouts_lists_compact_hint(crna_test_granule):
    """A granule with NEITHER layout must name both tried layouts."""
    path, _ = crna_test_granule
    broken = path.replace(".h5", "_neither.h5")
    with h5py.File(path, "r") as src, h5py.File(broken, "w") as dst:
        src.copy("science", dst)
        del dst["/science/SSAR/GCOV/grids/frequencyA/RHRH"]
    with pytest.raises(FileNotFoundError) as ei:
        NisarGcovReader.open_file(broken, band="S")
    msg = str(ei.value)
    assert "RHRH" in msg and "HHHH" in msg


def test_has_band_accepts_compact_pol(crna_test_granule, s_fullpol_granule):
    path_cr, _ = crna_test_granule
    path_fu, _ = s_fullpol_granule
    r1 = NisarGcovReader.open_file(path_cr, band="S")
    assert r1.has_band("S") is True
    r1.close()
    r2 = NisarGcovReader.open_file(path_fu, band="S")
    assert r2.has_band("S") is True
    r2.close()
