"""Round-10d test -- catalog provenance labels match the verification model.

All six features were verified with an L-ONLY two-sided local contrast, but the
shared property is called `mean_delta_sigma_sub_db`, which reads like a
cross-frequency L-S differential that was never observable in that mode. Each
feature must therefore carry an explicit `contrast_model`.
"""
import json
from pathlib import Path

CAT = (Path(__file__).resolve().parents[1] / "catalog" /
       "verified_anomalies.geojson")


def _features():
    return json.loads(CAT.read_text(encoding="utf-8"))["features"]


def test_every_feature_declares_its_contrast_model():
    for f in _features():
        p = f["properties"]
        assert p.get("contrast_model"), p.get("candidate_id")
        assert "SUSCEPTIBILITY surrogate" in p["contrast_model"]
        assert "mean_delta_sigma_sub_db" in p.get(
            "contrast_property_semantics", "")


def test_kutch_features_carry_the_dual_band_negative_result():
    kutch = [f["properties"] for f in _features()
             if f["properties"]["candidate_id"].startswith("kutch")]
    assert len(kutch) == 2
    for p in kutch:
        assert p["depth_estimate_m"] is None
        assert "outside the 3.5-9.5 dB band" in p["contrast_model"]
        assert p["depth_inversion_round10"]["status"] == \
            "DIFFERENTIAL_OUTSIDE_PENETRATION_BAND"


def test_sahara_features_do_not_claim_a_cross_frequency_differential():
    sah = [f["properties"] for f in _features()
           if f["properties"]["candidate_id"].startswith("sahara")]
    assert len(sah) == 4
    for p in sah:
        assert "outside the 3.5-9.5 dB band" not in p["contrast_model"]
        assert p["depth_estimate_m"] is None
