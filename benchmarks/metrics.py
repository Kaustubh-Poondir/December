import math
import unicodedata

from collections import defaultdict
from statistics import mean, median


MAX_SCORE = 5


def normalize_answer(text: str) -> str:

    text = unicodedata.normalize("NFKC", text)

    text = text.strip().casefold()

    return " ".join(text.split())


def exact_match(actual: str, expected: str) -> bool:

    return (
        normalize_answer(actual)
        == normalize_answer(expected)
    )


def score_exact(actual: str, expected: str) -> int:

    return MAX_SCORE if exact_match(
        actual, expected
    ) else 0


def score_routing(actual: str, expected: str) -> int:

    return MAX_SCORE if exact_match(
        actual, expected
    ) else 0


def validate_manual_score(score: int) -> int:

    if type(score) is not int:

        raise ValueError(
            "Manual score must be an integer"
        )

    if not 0 <= score <= MAX_SCORE:

        raise ValueError(
            "Manual score must be between 0 and 5"
        )

    return score


def calculate_percentage(
    score: float,
    maximum: float
):

    if maximum <= 0:
        return None

    return round(
        score / maximum * 100,
        2
    )


def summarize_scores(results: list[dict]) -> dict:

    scored = [
        result["score"]
        for result in results
        if result.get("score") is not None
    ]

    total_cases = len(results)
    scored_cases = len(scored)

    total_score = sum(scored)

    maximum_score = scored_cases * MAX_SCORE

    return {
        "total_cases": total_cases,
        "scored_cases": scored_cases,
        "pending_cases": total_cases - scored_cases,
        "failed_cases": sum(
            result.get("status") == "error"
            for result in results
        ),
        "total_score": total_score,
        "maximum_score": maximum_score,
        "average_score": (
            round(mean(scored), 2)
            if scored else None
        ),
        "percentage": calculate_percentage(
            total_score,
            maximum_score
        ),
        "coverage_percentage": calculate_percentage(
            scored_cases,
            total_cases
        )
    }


def summarize_categories(
    results: list[dict]
) -> dict:

    categories = defaultdict(list)

    for result in results:

        categories[result["category"]].append(
            result
        )

    return {
        category: summarize_scores(items)
        for category, items in categories.items()
    }


def summarize_accuracy(
    results: list[dict],
    evaluation_type: str
) -> dict:

    selected = [
        result
        for result in results
        if result.get("evaluation") == evaluation_type
    ]

    scored = [
        result
        for result in selected
        if result.get("score") is not None
    ]

    correct = sum(
        result["score"] == MAX_SCORE
        for result in scored
    )

    return {
        "total_cases": len(selected),
        "scored_cases": len(scored),
        "correct": correct,
        "incorrect": len(scored) - correct,
        "accuracy_percentage": calculate_percentage(
            correct,
            len(scored)
        )
    }


def summarize_numeric(values: list) -> dict:

    valid = [
        value
        for value in values
        if type(value) in (int, float)
        and math.isfinite(value)
        and value >= 0
    ]

    if not valid:

        return {
            "count": 0,
            "mean": None,
            "median": None,
            "minimum": None,
            "maximum": None
        }

    return {
        "count": len(valid),
        "mean": round(mean(valid), 2),
        "median": round(median(valid), 2),
        "minimum": round(min(valid), 2),
        "maximum": round(max(valid), 2)
    }


def summarize_performance(
    results: list[dict]
) -> dict:

    fields = (
        "tokens_per_second",
        "first_response_seconds",
        "total_seconds",
        "generated_tokens",
        "prompt_tokens"
    )

    successful = [
        result
        for result in results
        if result.get("status") != "error"
    ]

    return {
        field: summarize_numeric([
            result.get("metrics", {}).get(field)
            for result in successful
        ])
        for field in fields
    }


def summarize_mode_performance(
    results: list[dict]
) -> dict:

    modes = defaultdict(list)

    for result in results:

        mode = result.get("metrics", {}).get("mode")

        if mode in {"reflex", "cognitive"}:

            modes[mode].append(result)

    return {
        mode: summarize_performance(items)
        for mode, items in modes.items()
    }


def build_summary(results: list[dict]) -> dict:

    return {
        "overall": summarize_scores(results),
        "categories": summarize_categories(results),
        "exact_accuracy": summarize_accuracy(
            results, "exact"
        ),
        "routing_accuracy": summarize_accuracy(
            results, "routing"
        ),
        "performance": summarize_performance(results),
        "mode_performance": summarize_mode_performance(
            results
        )
    }