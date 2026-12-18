import argparse
import json

from pathlib import Path
from datetime import datetime, timezone

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import (
    Progress,
    BarColumn,
    TextColumn,
    TimeElapsedColumn
)

from benchmarks.evaluator import (
    EvaluationEngine,
    DEFAULT_DATASET,
    PROJECT_ROOT
)


console = Console()

RESULTS_DIR = (
    PROJECT_ROOT / "benchmarks" / "results"
)


def parse_arguments():

    parser = argparse.ArgumentParser(
        description="December Evaluation Framework"
    )

    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET,
        help="Evaluation dataset path"
    )

    parser.add_argument(
        "--category",
        nargs="+",
        help="Evaluate selected categories"
    )

    parser.add_argument(
        "--limit",
        type=int,
        help="Maximum number of cases"
    )

    parser.add_argument(
        "--review",
        type=Path,
        help="Review an existing evaluation report"
    )

    parser.add_argument(
        "--report",
        type=Path,
        help="Display an existing evaluation report"
    )

    parser.add_argument(
        "--list-categories",
        action="store_true",
        help="List available evaluation categories"
    )

    return parser.parse_args()


def save_report(report, path=None):

    if path is None:

        RESULTS_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d_%H%M%S_%f")

        path = (
            RESULTS_DIR
            / f"genesis_{timestamp}.json"
        )

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = path.with_suffix(
        path.suffix + ".tmp"
    )

    with temporary_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            allow_nan=False
        )

    temporary_path.replace(path)

    return path


def load_report(path):

    with Path(path).open(
        "r",
        encoding="utf-8-sig"
    ) as file:

        return json.load(file)


def format_percentage(value):

    if value is None:
        return "N/A"

    return f"{value:.2f}%"


def format_number(value):

    if value is None:
        return "N/A"

    return str(value)


def display_banner():

    console.print(
        Panel(
            "[bold cyan]D E C E M B E R[/]\n"
            "Genesis Evaluation Framework\n"
            "[dim]Version 0.1.0[/]",
            border_style="cyan",
            padding=(1, 3)
        )
    )


def display_summary(report):

    summary = report["summary"]

    overall = summary["overall"]

    table = Table(
        title="Overall Evaluation",
        border_style="cyan"
    )

    table.add_column("Metric")
    table.add_column("Value", style="cyan")

    rows = {
        "Model": report["metadata"]["model"],
        "Total cases": overall["total_cases"],
        "Scored cases": overall["scored_cases"],
        "Pending reviews": overall["pending_cases"],
        "Execution errors": overall["failed_cases"],
        "Total score": (
            f"{overall['total_score']}/"
            f"{overall['maximum_score']}"
        ),
        "Quality score": format_percentage(
            overall["percentage"]
        ),
        "Evaluation coverage": format_percentage(
            overall["coverage_percentage"]
        ),
        "Exact answer accuracy": format_percentage(
            summary["exact_accuracy"][
                "accuracy_percentage"
            ]
        ),
        "Routing accuracy": format_percentage(
            summary["routing_accuracy"][
                "accuracy_percentage"
            ]
        ),
        "Evaluation duration": (
            f"{report['metadata']['duration_seconds']} s"
        )
    }

    for name, value in rows.items():

        table.add_row(name, str(value))

    console.print(table)

    if overall["pending_cases"] > 0:

        console.print(
            "[yellow]Quality score is provisional. "
            "Manual reviews remain incomplete.[/]"
        )


def display_categories(report):

    table = Table(
        title="Category Performance",
        border_style="cyan"
    )

    table.add_column("Category")
    table.add_column("Scored")
    table.add_column("Pending")
    table.add_column("Quality")

    categories = report["summary"]["categories"]

    for category, stats in categories.items():

        table.add_row(
            category.replace("_", " ").title(),
            (
                f"{stats['scored_cases']}/"
                f"{stats['total_cases']}"
            ),
            str(stats["pending_cases"]),
            format_percentage(stats["percentage"])
        )

    console.print(table)


def display_performance(report):

    table = Table(
        title="Inference Performance",
        border_style="cyan"
    )

    table.add_column("Metric")
    table.add_column("Samples")
    table.add_column("Mean")
    table.add_column("Median")
    table.add_column("Min")
    table.add_column("Max")

    performance = report["summary"]["performance"]

    for metric, stats in performance.items():

        table.add_row(
            metric.replace("_", " ").title(),
            str(stats["count"]),
            format_number(stats["mean"]),
            format_number(stats["median"]),
            format_number(stats["minimum"]),
            format_number(stats["maximum"])
        )

    console.print(table)


def display_mode_performance(report):

    table = Table(
        title="Performance by Intelligence Mode",
        border_style="magenta"
    )

    table.add_column("Mode")
    table.add_column("Metric")
    table.add_column("Samples")
    table.add_column("Mean")
    table.add_column("Median")

    modes = report["summary"]["mode_performance"]

    for mode, performance in modes.items():

        for metric in (
            "tokens_per_second",
            "first_response_seconds",
            "total_seconds"
        ):

            stats = performance[metric]

            table.add_row(
                mode.upper(),
                metric.replace("_", " ").title(),
                str(stats["count"]),
                format_number(stats["mean"]),
                format_number(stats["median"])
            )

    console.print(table)


def display_report(report):

    display_summary(report)
    display_categories(report)
    display_performance(report)
    display_mode_performance(report)


def list_categories(dataset):

    categories = {}

    for case in dataset["cases"]:

        category = case["category"]

        categories[category] = (
            categories.get(category, 0) + 1
        )

    table = Table(
        title="Available Categories",
        border_style="cyan"
    )

    table.add_column("Category")
    table.add_column("Cases")

    for category, count in categories.items():

        table.add_row(
            category,
            str(count)
        )

    console.print(table)


def run_evaluation(args):

    dataset = EvaluationEngine.load_dataset(
        args.dataset
    )

    evaluator = EvaluationEngine()

    with Progress(
        TextColumn("[cyan]{task.description}"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}"),
        TimeElapsedColumn(),
        console=console
    ) as progress:

        task = progress.add_task(
            "Evaluating December",
            total=None
        )

        def update(index, total, result):

            progress.update(
                task,
                total=total,
                completed=index,
                description=result["id"]
            )

            score = result["score"]

            score_text = (
                f"{score}/5"
                if score is not None
                else "Pending review"
            )

            progress.console.print(
                f"{result['id']} | "
                f"{result['status']} | "
                f"{score_text}",
                markup=False
            )

        report = evaluator.evaluate_dataset(
            dataset,
            categories=args.category,
            limit=args.limit,
            progress_callback=update
        )

    path = save_report(report)

    display_report(report)

    console.print(
        "\n[green]Evaluation report saved:[/]"
    )

    console.print(str(path), markup=False)

    return path


def review_report(path):

    report = load_report(path)

    pending = [
        result
        for result in report["results"]
        if result["status"] == "awaiting_review"
    ]

    if not pending:

        console.print(
            "[green]No pending manual reviews.[/]"
        )

        display_report(report)

        return

    console.print(
        f"[cyan]{len(pending)} cases awaiting review.[/]"
    )

    console.print(
        "Score each response from 0 to 5.\n"
        "Enter s to skip or q to quit.\n"
        "Scores are saved after every completed review."
    )

    try:

        for index, result in enumerate(
            pending,
            start=1
        ):

            console.rule(
                f"Review {index}/{len(pending)}"
            )

            console.print(
                f"Case: {result['id']}",
                markup=False
            )

            console.print(
                f"Category: {result['category']}",
                markup=False
            )

            if result.get("history"):

                console.print("\n[bold]History[/]")

                for message in result["history"]:

                    console.print(
                        f"{message['role']}: "
                        f"{message['content']}",
                        markup=False
                    )

            console.print("\n[bold]Prompt[/]")

            console.print(
                result["prompt"],
                markup=False
            )

            console.print("\n[bold]Rubric[/]")

            console.print(
                result["rubric"],
                markup=False
            )

            console.print("\n[bold]December's response[/]")

            console.print(
                result["response"] or "",
                markup=False
            )

            completion = result.get(
                "metrics", {}
            ).get("completion_reason")

            if completion == "length":

                console.print(
                    "[yellow]Generation limit reached.[/]"
                )

            while True:

                value = console.input(
                    "\nScore (0-5, s, q): "
                ).strip().lower()

                if value == "q":

                    EvaluationEngine.refresh_summary(
                        report
                    )

                    save_report(report, path)

                    console.print(
                        "[green]Review progress saved.[/]"
                    )

                    return

                if value == "s":
                    break

                if value in {
                    "0", "1", "2", "3", "4", "5"
                }:

                    notes = console.input(
                        "Review notes (optional): "
                    ).strip()

                    EvaluationEngine.apply_manual_score(
                        result,
                        int(value),
                        notes
                    )

                    EvaluationEngine.refresh_summary(
                        report
                    )

                    save_report(report, path)

                    console.print(
                        "[green]Score saved.[/]"
                    )

                    break

                console.print(
                    "[red]Enter an integer from 0 to 5, "
                    "s, or q.[/]"
                )

    except (KeyboardInterrupt, EOFError):

        console.print(
            "\n[yellow]Review interrupted.[/]"
        )

    finally:

        EvaluationEngine.refresh_summary(report)

        save_report(report, path)

    display_report(report)


def main():

    args = parse_arguments()

    display_banner()

    try:

        if args.list_categories:

            dataset = EvaluationEngine.load_dataset(
                args.dataset
            )

            list_categories(dataset)

        elif args.report:

            report = load_report(args.report)

            EvaluationEngine.refresh_summary(report)

            display_report(report)

        elif args.review:

            review_report(args.review)

        else:

            run_evaluation(args)

    except (KeyboardInterrupt, EOFError):

        console.print(
            "\n[yellow]Evaluation interrupted.[/]"
        )

        return 130

    except Exception as error:

        console.print(
            "[red]Evaluation failed.[/]"
        )

        console.print(str(error), markup=False)

        return 1

    return 0


if __name__ == "__main__":

    raise SystemExit(main())