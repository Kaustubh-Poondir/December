import pytest

from benchmarks.metrics import (
    normalize_answer,
    exact_match,
    score_exact,
    score_routing,
    validate_manual_score,
    calculate_percentage,
    summarize_scores,
    summarize_categories,
    summarize_accuracy,
    summarize_numeric,
    summarize_performance,
    summarize_mode_performance,
    build_summary
)


def test_normalization():

    assert normalize_answer("  PYTHON  ") == "python"


def test_whitespace_normalization():

    assert normalize_answer("O(log   n)") == "o(log n)"


def test_unicode_normalization():

    assert normalize_answer("６０") == "60"


def test_exact_match():

    assert exact_match("Python", "python")


def test_incorrect_answer():

    assert not exact_match("61", "60")


def test_extra_text():

    assert not exact_match("Answer: 60", "60")


def test_exact_score():

    assert score_exact("60", "60") == 5
    assert score_exact("61", "60") == 0


def test_routing_score():

    assert score_routing("reflex", "reflex") == 5
    assert score_routing("reflex", "cognitive") == 0


def test_valid_manual_score():

    for score in range(6):

        assert validate_manual_score(score) == score


@pytest.mark.parametrize(
    "score",
    [-1, 6, 2.5, "5", True, None]
)
def test_invalid_manual_score(score):

    with pytest.raises(ValueError):

        validate_manual_score(score)


def test_percentage():

    assert calculate_percentage(8, 10) == 80.0


def test_zero_maximum():

    assert calculate_percentage(0, 0) is None


def test_score_summary():

    results = [
        {"score": 5},
        {"score": 3},
        {"score": 0}
    ]

    summary = summarize_scores(results)

    assert summary["total_score"] == 8
    assert summary["maximum_score"] == 15
    assert summary["percentage"] == 53.33


def test_pending_scores():

    results = [
        {"score": 5},
        {"score": None}
    ]

    summary = summarize_scores(results)

    assert summary["scored_cases"] == 1
    assert summary["pending_cases"] == 1
    assert summary["percentage"] == 100.0
    assert summary["coverage_percentage"] == 50.0


def test_empty_results():

    summary = summarize_scores([])

    assert summary["total_cases"] == 0
    assert summary["percentage"] is None


def test_failed_case():

    summary = summarize_scores([
        {"score": 0, "status": "error"}
    ])

    assert summary["failed_cases"] == 1
    assert summary["percentage"] == 0.0


def test_category_summary():

    results = [
        {"category": "coding", "score": 5},
        {"category": "coding", "score": 3},
        {"category": "reasoning", "score": 5}
    ]

    summary = summarize_categories(results)

    assert summary["coding"]["percentage"] == 80.0
    assert summary["reasoning"]["percentage"] == 100.0


def test_accuracy_summary():

    results = [
        {"evaluation": "exact", "score": 5},
        {"evaluation": "exact", "score": 0},
        {"evaluation": "manual", "score": 5}
    ]

    summary = summarize_accuracy(results, "exact")

    assert summary["correct"] == 1
    assert summary["incorrect"] == 1
    assert summary["accuracy_percentage"] == 50.0


def test_numeric_summary():

    summary = summarize_numeric([2, 3, 3, 4, 28])

    assert summary["mean"] == 8
    assert summary["median"] == 3
    assert summary["minimum"] == 2
    assert summary["maximum"] == 28


def test_invalid_numeric_values():

    summary = summarize_numeric([
        None,
        -1,
        "invalid",
        True,
        float("nan"),
        float("inf"),
        10
    ])

    assert summary["count"] == 1
    assert summary["mean"] == 10


def test_empty_numeric_summary():

    summary = summarize_numeric([])

    assert summary["count"] == 0
    assert summary["mean"] is None


def test_performance_summary():

    results = [
        {"metrics": {"tokens_per_second": 12}},
        {"metrics": {"tokens_per_second": 14}},
        {
            "status": "error",
            "metrics": {"tokens_per_second": 0}
        }
    ]

    summary = summarize_performance(results)

    assert summary["tokens_per_second"]["mean"] == 13
    assert summary["tokens_per_second"]["count"] == 2


def test_mode_performance():

    results = [
        {
            "metrics": {
                "mode": "reflex",
                "tokens_per_second": 14
            }
        },
        {
            "metrics": {
                "mode": "cognitive",
                "tokens_per_second": 12
            }
        }
    ]

    summary = summarize_mode_performance(results)

    assert (
        summary["reflex"]["tokens_per_second"]["mean"]
        == 14
    )

    assert (
        summary["cognitive"]["tokens_per_second"]["mean"]
        == 12
    )


def test_complete_summary():

    results = [
        {
            "category": "reasoning",
            "evaluation": "exact",
            "score": 5,
            "metrics": {
                "mode": "reflex",
                "tokens_per_second": 13
            }
        }
    ]

    summary = build_summary(results)

    assert summary["overall"]["percentage"] == 100.0
    assert "reasoning" in summary["categories"]
    assert "performance" in summary
    assert "mode_performance" in summary