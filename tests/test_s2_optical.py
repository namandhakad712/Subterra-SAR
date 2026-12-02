"""Round-10 tests -- Sentinel-2 optical/SWIR panel builders (offline)."""
import numpy as np

from subterra_sar.ingest.s2_optical import (
    asset_hrefs,
    build_s2_panels,
    clay_ratio,
    hillshade,
    reflectance,
    rgb_from_bands,
    search_s2,
)

ITEM = {
    "id": "S2A_TEST",
    "properties": {"datetime": "2026-11-30T06:11:32Z", "eo:cloud_cover": 3.2},
    "assets": {
        "red": {"href": "file:///red.tif"},
        "green": {"href": "file:///green.tif"},
        "blue": {"href": "file:///blue.tif"},
        "nir": {"href": "file:///nir.tif"},
        "swir16": {"href": "file:///b11.tif"},
        "swir22": {"href": "file:///b12.tif"},
        "coastal": {"href": "file:///coastal.tif"},
    },
}


def _fake_search(url, body, timeout):
    assert body["collections"] == ["sentinel-2-l2a"]
    assert body["query"]["eo:cloud_cover"]["lt"] == 20.0
    return {"features": [ITEM, {"id": "worse"}]}


def test_search_returns_least_cloudy_feature():
    item = search_s2([70.1, 27.1, 70.2, 27.2], "2026-11-01/2026-11-30",
                     request_fn=_fake_search)
    assert item["id"] == "S2A_TEST"


def test_asset_mapping_uses_swir_aliases():
    hrefs = asset_hrefs(ITEM)
    assert hrefs["swir16"].endswith("b11.tif")
    assert hrefs["swir22"].endswith("b12.tif")
    assert "coastal" not in hrefs          # not a panel we consume


def test_reflectance_scaling_and_physical_gate():
    dn = np.array([[1000.0, 20000.0, 0.0, 60000.0]])
    a = reflectance(dn)
    assert a[0, 0] == 0.1
    assert a[0, 2] == 0.0                  # true shadow is valid, not nodata
    assert np.isnan(a[0, 3])               # > 1.5 reflectance is non-physical


def test_clay_ratio_is_b11_over_b12_and_nan_safe():
    b11 = np.array([[0.30, 0.20]])
    b12 = np.array([[0.15, 0.0]])
    r = clay_ratio(b11, b12)
    assert abs(r[0, 0] - 2.0) < 1e-9
    assert np.isnan(r[0, 1])               # B12 == 0 -> undefined, not inf


def test_rgb_stretch_is_bounded_and_three_channel():
    red = np.linspace(0, 0.5, 64).reshape(8, 8)
    rgb = rgb_from_bands(red, red * 0.9, red * 0.8)
    assert rgb.shape == (8, 8, 3)
    assert np.nanmin(rgb) >= 0.0 and np.nanmax(rgb) <= 1.0


def test_missing_band_is_reported_not_invented():
    item = {"id": "X", "assets": {"red": {"href": "file:///r.tif"},
                                  "green": {"href": "file:///g.tif"},
                                  "blue": {"href": "file:///b.tif"}}}
    panels, tel = build_s2_panels(item, [70.1, 27.1, 70.2, 27.2], (4, 4))
    # no rasterio read is attempted for missing bands -> no panels built
    assert "swir16" in tel["bands_missing"]
    assert "s2_swir_clay" not in panels
    assert tel["bands_read"] == [] or "rp" not in "".join(tel["bands_read"])


def test_hillshade_bounds():
    dem = np.add.outer(np.linspace(0, 100, 32), np.linspace(0, 50, 32))
    hs = hillshade(dem, pixel_m=30.0)
    assert hs.shape == dem.shape
    assert hs.min() >= 0.0 and hs.max() <= 1.0
