from feature_flags.hashing import stable_bucket


def test_same_input_always_gives_same_bucket():
    assert stable_bucket("user-1", "flag-a") == stable_bucket("user-1", "flag-a")


def test_bucket_is_within_valid_range():
    for i in range(200):
        bucket = stable_bucket(f"user-{i}", "flag-a")
        assert 0 <= bucket < 100


def test_different_salts_give_independent_assignment():
    # o mesmo usuario pode estar dentro do rollout de um flag e fora de outro.
    buckets = {stable_bucket("user-1", f"flag-{i}") for i in range(20)}
    assert len(buckets) > 1  # nao deveria sempre cair no mesmo balde


def test_distribution_is_reasonably_uniform():
    buckets = [stable_bucket(f"user-{i}", "flag-a") for i in range(10_000)]
    below_50 = sum(1 for b in buckets if b < 50)
    # com 10000 amostras, a fracao abaixo de 50 deve ficar perto de 50%.
    assert 0.45 <= below_50 / len(buckets) <= 0.55
