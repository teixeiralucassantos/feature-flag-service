import pytest

from feature_flags.flag import FeatureFlag, InvalidVariantWeightsError


def test_valid_flag_construction():
    flag = FeatureFlag(key="novo-checkout", rollout_percentage=50.0)
    assert flag.rollout_percentage == 50.0


def test_rollout_percentage_out_of_range_raises():
    with pytest.raises(ValueError):
        FeatureFlag(key="x", rollout_percentage=150.0)


def test_variant_weights_must_sum_to_100():
    with pytest.raises(InvalidVariantWeightsError):
        FeatureFlag(key="x", variants={"a": 30.0, "b": 30.0})


def test_variant_weights_summing_to_100_is_valid():
    flag = FeatureFlag(key="x", variants={"a": 50.0, "b": 50.0})
    assert sum(flag.variants.values()) == 100.0
