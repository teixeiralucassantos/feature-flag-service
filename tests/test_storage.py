import pytest

from feature_flags.flag import FeatureFlag
from feature_flags.rules import TargetingRule
from feature_flags.storage import FlagNotFoundError, FlagRepository


def test_save_and_get_round_trips():
    repo = FlagRepository(":memory:")
    flag = FeatureFlag(
        key="x", enabled=True, rollout_percentage=50.0,
        targeting_rules=[TargetingRule("pais", "eq", "BR")],
        variants={"a": 60.0, "b": 40.0},
    )
    repo.save(flag)
    loaded = repo.get("x")
    assert loaded.key == "x"
    assert loaded.rollout_percentage == 50.0
    assert loaded.targeting_rules == [TargetingRule("pais", "eq", "BR")]
    assert loaded.variants == {"a": 60.0, "b": 40.0}


def test_save_upserts_existing_flag():
    repo = FlagRepository(":memory:")
    repo.save(FeatureFlag(key="x", rollout_percentage=10.0))
    repo.save(FeatureFlag(key="x", rollout_percentage=90.0))
    assert repo.get("x").rollout_percentage == 90.0


def test_get_missing_flag_raises():
    repo = FlagRepository(":memory:")
    with pytest.raises(FlagNotFoundError):
        repo.get("nao-existe")


def test_list_all_returns_every_flag():
    repo = FlagRepository(":memory:")
    repo.save(FeatureFlag(key="a"))
    repo.save(FeatureFlag(key="b"))
    assert {f.key for f in repo.list_all()} == {"a", "b"}


def test_delete_removes_flag():
    repo = FlagRepository(":memory:")
    repo.save(FeatureFlag(key="x"))
    repo.delete("x")
    with pytest.raises(FlagNotFoundError):
        repo.get("x")
