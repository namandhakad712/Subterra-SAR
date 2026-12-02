"""Round-10c test -- the 3-year-max NDVI fetcher actually produces NDVI.

Bug found while wiring Gate 3 into the fusion path: the UTM->lon/lat corner
conversion unpacked `Transformer.transform`'s two arrays into four scalars, so
the call raised ValueError and the NDVI product was ALWAYS unavailable. Gate 3
then ran with no farm mask (an INCOMPLETE_INPUTS pass).
"""
import numpy as np
import pytest

from subterra_sar.ingest.auxdata import fetch_ndvi_multiyear_max

UTM = [598000.0, 3005000.0, 648000.0, 3055000.0]
EPSG = 32642
SHAPE = (16, 16)


def test_ndvi_is_computed_when_items_are_readable():
    captured = {}

    def item_fetch(bbox_lonlat, year, limit):
        captured["bbox"] = bbox_lonlat
        return [{"id": f"S2-{year}", "datetime": f"{year}-06-01T00:00:00Z"}]

    def asset_reader(item, bbox_utm, epsg, out_shape):
        red = np.full(out_shape, 0.10)
        nir = np.full(out_shape, 0.40)      # NDVI = 0.6
        return red, nir

    ndvi, tel = fetch_ndvi_multiyear_max(UTM, EPSG, SHAPE,
                                         years=(2026,),
                                         item_fetch=item_fetch,
                                         asset_reader=asset_reader)
    assert ndvi is not None
    assert ndvi.shape == SHAPE
    assert np.nanmean(ndvi) == pytest.approx(0.6, abs=1e-6)
    assert tel["status"] == "OK"
    assert tel["n_dates"] == 1
    # the lon/lat bbox must be a sane 4-tuple around the Thar window
    lon_min, lat_min, lon_max, lat_max = captured["bbox"]
    assert 69.0 < lon_min < lon_max < 72.0
    assert 26.0 < lat_min < lat_max < 29.0


def test_no_readable_items_is_unavailable_not_zero_ndvi():
    def item_fetch(bbox_lonlat, year, limit):
        return []

    ndvi, tel = fetch_ndvi_multiyear_max(UTM, EPSG, SHAPE, years=(2026,),
                                         item_fetch=item_fetch)
    assert ndvi is None
    assert tel["status"] == "UNAVAILABLE"
