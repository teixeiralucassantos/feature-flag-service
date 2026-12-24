from feature_flags.evaluator import evaluate_flag
from feature_flags.flag import FeatureFlag
from feature_flags.rules import TargetingRule


def test_disabled_flag_is_always_off_regardless_of_rollout():
    flag = FeatureFlag(key="x", enabled=False, rollout_percentage=100.0)
    result = evaluate_flag(flag, "qualquer-usuario")
    assert result.enabled is False
    assert result.reason == "flag_disabled"


def test_full_rollout_is_always_on():
    flag = FeatureFlag(key="x", enabled=True, rollout_percentage=100.0)
    for i in range(50):
        result = evaluate_flag(flag, f"user-{i}")
        assert result.enabled is True
        assert result.reason == "in_rollout"


def test_zero_rollout_is_always_off_without_targeting():
    flag = FeatureFlag(key="x", enabled=True, rollout_percentage=0.0)
    for i in range(50):
        result = evaluate_flag(flag, f"user-{i}")
        assert result.enabled is False
        assert result.reason == "not_in_rollout"


def test_same_user_gets_consistent_result_across_evaluations():
    flag = FeatureFlag(key="x", enabled=True, rollout_percentage=50.0)
    first = evaluate_flag(flag, "user-fixo")
    for _ in range(10):
        assert evaluate_flag(flag, "user-fixo").enabled == first.enabled


def test_targeting_rule_overrides_rollout_percentage():
    flag = FeatureFlag(
        key="x", enabled=True, rollout_percentage=0.0,
        targeting_rules=[TargetingRule("time", "eq", "qa")],
    )
    result = evaluate_flag(flag, "qualquer-usuario", context={"time": "qa"})
    assert result.enabled is True
    assert result.reason == "targeting_rule_matched"


def test_targeting_rule_that_does_not_match_falls_back_to_rollout():
    flag = FeatureFlag(
        key="x", enabled=True, rollout_percentage=0.0,
        targeting_rules=[TargetingRule("time", "eq", "qa")],
    )
    result = evaluate_flag(flag, "qualquer-usuario", context={"time": "vendas"})
    assert result.enabled is False
    assert result.reason == "not_in_rollout"


def test_rollout_percentage_approximately_matches_target_fraction():
    flag = FeatureFlag(key="x", enabled=True, rollout_percentage=30.0)
    results = [evaluate_flag(flag, f"user-{i}") for i in range(5000)]
    enabled_fraction = sum(1 for r in results if r.enabled) / len(results)
    assert 0.25 <= enabled_fraction <= 0.35


def test_variant_selection_respects_weights_approximately():
    flag = FeatureFlag(key="x", enabled=True, rollout_percentage=100.0, variants={"a": 70.0, "b": 30.0})
    results = [evaluate_flag(flag, f"user-{i}") for i in range(5000)]
    a_count = sum(1 for r in results if r.variant == "a")
    assert 0.65 <= a_count / len(results) <= 0.75
