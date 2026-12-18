import json

from pathlib import Path
from datetime import datetime, timezone
from time import perf_counter
from copy import deepcopy

from december.core.engine import DecemberEngine
from december.core.modes import RoutingMode
from december.conversation.context import ContextManager

from benchmarks.metrics import (
    score_exact,
    score_routing,
    validate_manual_score,
    build_summary
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DATASET = (
    PROJECT_ROOT
    / "benchmarks"
    / "datasets"
    / "genesis_baseline.json"
)


class DatasetValidationError(ValueError):
    pass


class EvaluationEngine:

    VALID_METHODS = {
        "exact",
        "manual",
        "routing"
    }

    def __init__(self, engine=None):

        self.engine = (
            engine if engine is not None
            else DecemberEngine()
        )

    @classmethod
    def validate_dataset(cls, dataset):

        if not isinstance(dataset, dict):
            raise DatasetValidationError(
                "Dataset must be a JSON object"
            )

        metadata = dataset.get("metadata")
        cases = dataset.get("cases")

        if not isinstance(metadata, dict):
            raise DatasetValidationError(
                "Missing or invalid metadata"
            )

        if not isinstance(cases, list) or not cases:
            raise DatasetValidationError(
                "Dataset must contain evaluation cases"
            )

        if metadata.get("total_cases") != len(cases):
            raise DatasetValidationError(
                "Metadata case count does not match dataset"
            )

        seen_ids = set()

        for case in cases:

            if not isinstance(case, dict):
                raise DatasetValidationError(
                    "Each case must be an object"
                )

            required_fields = (
                "id",
                "category",
                "prompt",
                "evaluation"
            )

            for field in required_fields:

                value = case.get(field)

                if (
                    not isinstance(value, str)
                    or not value.strip()
                ):

                    raise DatasetValidationError(
                        f"Invalid or missing field: {field}"
                    )

            case_id = case["id"]

            if case_id in seen_ids:

                raise DatasetValidationError(
                    f"Duplicate case ID: {case_id}"
                )

            seen_ids.add(case_id)

            method = case["evaluation"]

            if method not in cls.VALID_METHODS:

                raise DatasetValidationError(
                    f"Invalid evaluation method: {method}"
                )

            required = (
                "rubric" if method == "manual"
                else "expected"
            )

            value = case.get(required)

            if (
                not isinstance(value, str)
                or not value.strip()
            ):

                raise DatasetValidationError(
                    f"{case_id}: Missing {required}"
                )

            if method == "routing":

                if case["expected"] not in {
                    "reflex", "cognitive"
                }:

                    raise DatasetValidationError(
                        f"{case_id}: Invalid expected mode"
                    )

            history = case.get("history", [])

            if (
                not isinstance(history, list)
                or len(history) % 2 != 0
                or any(
                    not isinstance(m, dict)
                    for m in history
                )
            ):

                raise DatasetValidationError(
                    f"{case_id}: Invalid history"
                )

            try:

                ContextManager.validate_history(history)

            except ValueError as error:

                raise DatasetValidationError(
                    f"{case_id}: {error}"
                ) from error

        return dataset

    @classmethod
    def load_dataset(cls, path=DEFAULT_DATASET):

        path = Path(path)

        with path.open(
            "r",
            encoding="utf-8-sig"
        ) as file:

            dataset = json.load(file)

        return cls.validate_dataset(dataset)

    @staticmethod
    def build_messages(case):

        messages = deepcopy(
            case.get("history", [])
        )

        messages.append({
            "role": "user",
            "content": case["prompt"]
        })

        return messages

    @staticmethod
    def create_result(case):

        return {
            "id": case["id"],
            "category": case["category"],
            "prompt": case["prompt"],
            "history": deepcopy(
                case.get("history", [])
            ),
            "evaluation": case["evaluation"],
            "expected": case.get("expected"),
            "rubric": case.get("rubric"),
            "response": None,
            "selected_mode": None,
            "score": None,
            "status": "pending",
            "metrics": {},
            "context": {},
            "routing": {},
            "review_notes": "",
            "error": None,
            "wall_time_seconds": None
        }

    def evaluate_case(self, case):

        result = self.create_result(case)

        start_time = perf_counter()

        try:

            self.engine.clear_diagnostics()

            self.engine.set_routing_mode(
                RoutingMode.AUTO
            )

            method = case["evaluation"]

            if method == "routing":

                decision = self.engine.resolve_mode(
                    case["prompt"]
                )

                result["selected_mode"] = (
                    decision.mode.value
                )

                result["routing"] = {
                    "score": decision.score,
                    "reason": decision.reason
                }

                result["score"] = score_routing(
                    decision.mode.value,
                    case["expected"]
                )

                result["status"] = "scored"

            else:

                messages = self.build_messages(case)

                response = "".join(
                    self.engine.generate(messages)
                )

                result["response"] = response

                result["selected_mode"] = (
                    self.engine.get_mode()
                )

                result["metrics"] = deepcopy(
                    self.engine.last_metrics
                )

                result["context"] = (
                    self.engine.get_context_statistics()
                )

                decision = self.engine.last_decision

                if decision is not None:

                    result["routing"] = {
                        "score": decision.score,
                        "reason": decision.reason
                    }

                if not response.strip():

                    raise RuntimeError(
                        "No visible response generated"
                    )

                if method == "exact":

                    result["score"] = score_exact(
                        response,
                        case["expected"]
                    )

                    result["status"] = "scored"

                elif method == "manual":

                    result["status"] = "awaiting_review"

                else:

                    raise DatasetValidationError(
                        f"Unsupported method: {method}"
                    )

        except Exception as error:

            result["score"] = 0
            result["status"] = "error"
            result["error"] = str(error)

        finally:

            result["wall_time_seconds"] = round(
                perf_counter() - start_time,
                4
            )

        return result

    def evaluate_dataset(
        self,
        dataset,
        categories=None,
        limit=None,
        progress_callback=None
    ):

        self.validate_dataset(dataset)

        cases = dataset["cases"]

        if categories is not None:

            if isinstance(categories, str):
                categories = {categories}
            else:
                categories = set(categories)

            cases = [
                case for case in cases
                if case["category"] in categories
            ]

        if limit is not None:

            if type(limit) is not int or limit <= 0:

                raise ValueError(
                    "Limit must be a positive integer"
                )

            cases = cases[:limit]

        if not cases:

            raise ValueError(
                "No matching evaluation cases"
            )

        requires_inference = any(
            case["evaluation"] != "routing"
            for case in cases
        )

        if (
            requires_inference
            and not self.engine.check_connection()
        ):

            raise ConnectionError(
                self.engine.connection_error
                or "December is unavailable"
            )

        started_at = datetime.now(timezone.utc)
        start_time = perf_counter()

        results = []

        previous_policy = (
            self.engine.get_routing_mode()
        )

        try:

            for index, case in enumerate(
                cases, start=1
            ):

                result = self.evaluate_case(case)

                results.append(result)

                if progress_callback is not None:

                    progress_callback(
                        index,
                        len(cases),
                        result
                    )

        finally:

            self.engine.set_routing_mode(
                RoutingMode(previous_policy)
            )

        return {
            "metadata": {
                "dataset": deepcopy(
                    dataset["metadata"]
                ),
                "model": self.engine.model,
                "settings": deepcopy(
                    self.engine.config.settings
                ),
                "started_at": started_at.isoformat(),
                "completed_at": (
                    datetime.now(timezone.utc).isoformat()
                ),
                "duration_seconds": round(
                    perf_counter() - start_time,
                    2
                ),
                "evaluated_cases": len(results)
            },
            "results": results,
            "summary": build_summary(results)
        }

    @staticmethod
    def apply_manual_score(
        result,
        score,
        notes=""
    ):

        if result["evaluation"] != "manual":

            raise ValueError(
                "Only manual cases can be reviewed"
            )

        if result["status"] not in {
            "awaiting_review", "scored"
        }:

            raise ValueError(
                "Case is not available for manual review"
            )

        result["score"] = validate_manual_score(score)

        result["review_notes"] = str(notes)

        result["status"] = "scored"

        return result

    @staticmethod
    def refresh_summary(report):

        report["summary"] = build_summary(
            report["results"]
        )

        return report["summary"]