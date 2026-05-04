"""Tiny CLI: `agent-evals run <dataset.jsonl>` and `agent-evals providers`.

Intentionally minimal — load a dataset, run the default ChatAgent, apply a
basic grader, write an HTML report. For anything richer, write a Python
script using the API.

Provider is auto-detected from env unless you pass --provider.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from agent_evals import EvalHarness, TaskSet
from agent_evals.agents import ChatAgent
from agent_evals.graders import ContainsAll, ContainsAny, Composite
from agent_evals.providers import get_provider, list_available
from agent_evals.reports import write_html_report


def cmd_providers(_args: argparse.Namespace) -> int:
    print("Provider readiness:")
    for name, status in list_available().items():
        marker = "✓" if status == "ready" or status.startswith("trying") else "✗"
        print(f"  {marker} {name:<10s} {status}")
    print(
        "\nAuto-detection order: AGENT_EVALS_PROVIDER → ANTHROPIC_API_KEY → "
        "OPENAI_API_KEY → fall back to Ollama."
    )
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    dataset = Path(args.dataset)
    if not dataset.exists():
        print(f"dataset not found: {dataset}", file=sys.stderr)
        return 2

    try:
        provider = get_provider(args.provider, model=args.model) if args.model else get_provider(args.provider)
    except Exception as e:  # noqa: BLE001
        print(f"could not initialize provider: {e}", file=sys.stderr)
        return 2

    print(f"using provider: {provider.name} (model: {provider.model})")

    tasks = TaskSet.from_jsonl(dataset)
    if args.max_tasks:
        tasks = TaskSet([t for t in tasks][: args.max_tasks])

    grader = Composite([ContainsAll(), ContainsAny()], mode="all", name="content")
    harness = EvalHarness(
        agent=ChatAgent(provider=provider),
        graders=[grader],
        trials_per_task=args.trials,
        max_workers=args.workers,
        run_dir=Path(args.run_dir),
    )
    result = harness.run(tasks)
    print("\n" + result.summary())

    if args.report:
        path = write_html_report(result, args.report)
        print(f"report: {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="agent-evals", description="Run agent evaluations.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="Run an eval against a JSONL dataset.")
    run.add_argument("dataset", help="Path to a JSONL dataset (one Task per line).")
    run.add_argument("--provider", default=None, help="anthropic | openai | ollama (default: auto-detect).")
    run.add_argument("--model", default=None, help="Model name for the provider.")
    run.add_argument("--max-tasks", type=int, default=0, help="Limit the number of tasks.")
    run.add_argument("--trials", type=int, default=1, help="Trials per task.")
    run.add_argument("--workers", type=int, default=4, help="Parallel workers.")
    run.add_argument("--run-dir", default="runs", help="Directory for JSONL run output.")
    run.add_argument("--report", default="reports/latest.html", help="HTML report path.")
    run.set_defaults(func=cmd_run)

    prov = sub.add_parser("providers", help="Show which providers are reachable.")
    prov.set_defaults(func=cmd_providers)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
