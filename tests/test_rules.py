import pytest

from feature_flags.rules import TargetingRule, UnknownOperatorError, all_rules_match


def test_eq_operator():
    rule = TargetingRule("pais", "eq", "BR")
    assert rule.matches({"pais": "BR"}) is True
    assert rule.matches({"pais": "US"}) is False


def test_in_operator():
    rule = TargetingRule("plano", "in", ["premium", "enterprise"])
    assert rule.matches({"plano": "premium"}) is True
    assert rule.matches({"plano": "free"}) is False


def test_gt_and_lt_operators():
    assert TargetingRule("idade", "gt", 18).matches({"idade": 20}) is True
    assert TargetingRule("idade", "lt", 18).matches({"idade": 20}) is False


def test_missing_attribute_never_matches():
    rule = TargetingRule("pais", "eq", "BR")
    assert rule.matches({}) is False


def test_unknown_operator_raises():
    rule = TargetingRule("x", "contains", "y")
    with pytest.raises(UnknownOperatorError):
        rule.matches({"x": "yz"})


def test_all_rules_match_requires_every_rule():
    rules = [TargetingRule("pais", "eq", "BR"), TargetingRule("plano", "eq", "premium")]
    assert all_rules_match(rules, {"pais": "BR", "plano": "premium"}) is True
    assert all_rules_match(rules, {"pais": "BR", "plano": "free"}) is False
