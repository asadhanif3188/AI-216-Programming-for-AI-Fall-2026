import pytest

from app.evaluation import (
    hit_rate_at_k,
    mean_reciprocal_rank,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def test_precision_recall_hit_rate_and_reciprocal_rank():
    retrieved = ["a", "x", "b"]
    relevant = {"a", "b"}

    assert precision_at_k(retrieved, relevant, 3) == pytest.approx(2 / 3)
    assert recall_at_k(retrieved, relevant, 3) == pytest.approx(1.0)
    assert hit_rate_at_k(retrieved, relevant, 3) == 1.0
    assert reciprocal_rank(retrieved, relevant, 3) == 1.0


def test_reciprocal_rank_rewards_earlier_relevant_result():
    assert reciprocal_rank(["x", "b", "a"], {"a", "b"}, 3) == pytest.approx(0.5)


def test_metrics_validate_k_and_handle_no_relevant_ids():
    with pytest.raises(ValueError):
        precision_at_k(["a"], {"a"}, 0)
    assert recall_at_k(["a"], set(), 3) == 0.0
    assert hit_rate_at_k(["a"], {"b"}, 1) == 0.0
    assert reciprocal_rank(["a"], {"b"}) == 0.0


def test_mean_reciprocal_rank():
    ranked = [["a", "x"], ["x", "b"]]
    relevant = [{"a"}, {"b"}]
    assert mean_reciprocal_rank(ranked, relevant) == pytest.approx(0.75)
