import json

import pytest

from types import SimpleNamespace

from benchmarks.evaluator import (
    EvaluationEngine,
    DatasetValidationError
)

from december.core.modes import (
    IntelligenceMode,
    RoutingMode
)

from december.core.router import IntelligenceRouter


class FakeEngine:

    def __init__(self):

        self.model = "december:test"

        self.config = SimpleNamespace(settings={})

        self.routing_mode = RoutingMode.AUTO

        self.router = IntelligenceRouter()

        self.mode = IntelligenceMode.REFLEX

        self.response = "60"
        self.should_fail = False
        self.connected = True
        self.connection_error = None
        self.inference_calls = 0
        self.last_messages = []

        self.clear_diagnostics()

    def clear_diagnostics(self):

        self.last_metrics = {}
        self.last_decision = None

    def check_connection(self):

        return self.connected

    def set_routing_mode(self, mode):

        self.routing_mode = RoutingMode(mode)

    def get_routing_mode(self):

        return self.routing_mode.value

    def get_mode(self):

        return self.mode.value

    def resolve_mode(self, prompt):

        self.last_decision = self.router.route(prompt)

        self.mode = self.last_decision.mode

        return self.last_decision

    def get_context_statistics(self):

        return {
            "enabled": True,
            "prepared": True
        }

    def generate(self, messages):

        self.inference_calls += 1

        self.last_messages = messages

        if self.should_fail:

            raise RuntimeError("Simulated inference failure")

        self.resolve_mode(messages[-1]["content"])

        self.last_metrics = {
            "mode": self.mode.value,
            "tokens_per_second": 13.5,
            "first_response_seconds": 0.5,
            "total_seconds": 1.0,
            "generated_tokens": 2,
            "completion_reason": "stop"
        }

        yield self.response


def make_case(method="exact"):

    case = {
        "id": "TEST_001",
        "category": "reasoning",
        "prompt": "What is 30 + 30?",
        "evaluation": method
    }

    if method == "manual":

        case["rubric"] = "Correctly answers the question"

    elif method == "routing":

        case["expected"] = "reflex"

    else:

        case["expected"] = "60"

    return case


def make_dataset(cases=None):

    if cases is None:
        cases = [make_case()]

    return {
        "metadata": {
            "name": "Test dataset",
            "total_cases": len(cases)
        },
        "cases": cases
    }


def test_valid_dataset():

    dataset = make_dataset()

    assert (
        EvaluationEngine.validate_dataset(dataset)
        == dataset
    )


def test_invalid_case_count():

    dataset = make_dataset()

    dataset["metadata"]["total_cases"] = 99

    with pytest.raises(DatasetValidationError):

        EvaluationEngine.validate_dataset(dataset)


def test_duplicate_ids():

    dataset = make_dataset([
        make_case(),
        make_case()
    ])

    with pytest.raises(DatasetValidationError):

        EvaluationEngine.validate_dataset(dataset)


def test_missing_prompt():

    case = make_case()

    del case["prompt"]

    with pytest.raises(DatasetValidationError):

        EvaluationEngine.validate_dataset(
            make_dataset([case])
        )


def test_invalid_method():

    case = make_case("invalid")

    with pytest.raises(DatasetValidationError):

        EvaluationEngine.validate_dataset(
            make_dataset([case])
        )


def test_missing_rubric():

    case = make_case("manual")

    del case["rubric"]

    with pytest.raises(DatasetValidationError):

        EvaluationEngine.validate_dataset(
            make_dataset([case])
        )


def test_invalid_history():

    case = make_case()

    case["history"] = [
        {"role": "assistant", "content": "Hello"},
        {"role": "user", "content": "Hi"}
    ]

    with pytest.raises(DatasetValidationError):

        EvaluationEngine.validate_dataset(
            make_dataset([case])
        )


def test_load_dataset(tmp_path):

    path = tmp_path / "dataset.json"

    path.write_text(
        json.dumps(make_dataset()),
        encoding="utf-8"
    )

    dataset = EvaluationEngine.load_dataset(path)

    assert len(dataset["cases"]) == 1


def test_build_messages():

    case = make_case()

    case["history"] = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hey"}
    ]

    messages = EvaluationEngine.build_messages(case)

    assert len(messages) == 3
    assert messages[-1]["role"] == "user"
    assert len(case["history"]) == 2


def test_exact_evaluation():

    evaluator = EvaluationEngine(FakeEngine())

    result = evaluator.evaluate_case(make_case())

    assert result["score"] == 5
    assert result["status"] == "scored"
    assert result["response"] == "60"


def test_incorrect_evaluation():

    engine = FakeEngine()

    engine.response = "61"

    evaluator = EvaluationEngine(engine)

    result = evaluator.evaluate_case(make_case())

    assert result["score"] == 0


def test_manual_evaluation():

    evaluator = EvaluationEngine(FakeEngine())

    result = evaluator.evaluate_case(
        make_case("manual")
    )

    assert result["score"] is None
    assert result["status"] == "awaiting_review"


def test_routing_without_inference():

    engine = FakeEngine()

    evaluator = EvaluationEngine(engine)

    result = evaluator.evaluate_case(
        make_case("routing")
    )

    assert result["score"] == 5
    assert engine.inference_calls == 0


def test_inference_failure():

    engine = FakeEngine()

    engine.should_fail = True

    evaluator = EvaluationEngine(engine)

    result = evaluator.evaluate_case(make_case())

    assert result["status"] == "error"
    assert result["score"] == 0
    assert result["error"] is not None


def test_empty_response():

    engine = FakeEngine()

    engine.response = "   "

    evaluator = EvaluationEngine(engine)

    result = evaluator.evaluate_case(make_case())

    assert result["status"] == "error"


def test_evaluate_dataset():

    evaluator = EvaluationEngine(FakeEngine())

    report = evaluator.evaluate_dataset(
        make_dataset()
    )

    assert len(report["results"]) == 1

    assert (
        report["summary"]["overall"]["percentage"]
        == 100.0
    )


def test_category_filter():

    evaluator = EvaluationEngine(FakeEngine())

    second = make_case()

    second["id"] = "TEST_002"
    second["category"] = "coding"

    dataset = make_dataset([
        make_case(),
        second
    ])

    report = evaluator.evaluate_dataset(
        dataset,
        categories=["coding"]
    )

    assert len(report["results"]) == 1
    assert report["results"][0]["category"] == "coding"


def test_evaluation_limit():

    evaluator = EvaluationEngine(FakeEngine())

    second = make_case()

    second["id"] = "TEST_002"

    report = evaluator.evaluate_dataset(
        make_dataset([make_case(), second]),
        limit=1
    )

    assert len(report["results"]) == 1


def test_manual_scoring():

    evaluator = EvaluationEngine(FakeEngine())

    result = evaluator.evaluate_case(
        make_case("manual")
    )

    evaluator.apply_manual_score(
        result,
        4,
        "Good response"
    )

    assert result["score"] == 4
    assert result["status"] == "scored"
    assert result["review_notes"] == "Good response"


def test_refresh_summary():

    evaluator = EvaluationEngine(FakeEngine())

    report = evaluator.evaluate_dataset(
        make_dataset([make_case("manual")])
    )

    evaluator.apply_manual_score(
        report["results"][0],
        4
    )

    summary = evaluator.refresh_summary(report)

    assert summary["overall"]["percentage"] == 80.0


def test_connection_failure():

    engine = FakeEngine()

    engine.connected = False

    evaluator = EvaluationEngine(engine)

    with pytest.raises(ConnectionError):

        evaluator.evaluate_dataset(make_dataset())


def test_restore_routing_policy():

    engine = FakeEngine()

    engine.set_routing_mode(RoutingMode.COGNITIVE)

    evaluator = EvaluationEngine(engine)

    evaluator.evaluate_dataset(make_dataset())

    assert engine.get_routing_mode() == "cognitive"


def test_progress_callback():

    evaluator = EvaluationEngine(FakeEngine())

    updates = []

    evaluator.evaluate_dataset(
        make_dataset(),
        progress_callback=lambda i, n, r: (
            updates.append((i, n, r["id"]))
        )
    )

    assert updates == [(1, 1, "TEST_001")]