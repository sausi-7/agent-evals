"""12 — Run the same eval across Claude, OpenAI, and Ollama side-by-side.

This is the script that pays for itself the next time you wonder
"is the new model worth switching to?". Same tasks, same graders,
three different model backends, one comparison table.

Set whichever keys you have. The script auto-skips providers it can't reach.

Read next: 13_ollama_local.py
"""

from __future__ import annotations

import os
from typing import Any

from agent_evals import EvalHarness, Task, TaskSet
from agent_evals.agents import ChatAgent
from agent_evals.graders import ContainsAll, ContainsAny, Composite


def maybe_provider(name: str, **kwargs: Any):
    """Try to construct a provider; return None if SDK or key is missing."""
    try:
        from agent_evals.providers import get_provider
        return get_provider(name, **kwargs)
    except Exception as e:
        print(f"  [skip {name}] {type(e).__name__}: {e}")
        return None


def main() -> None:
    tasks = TaskSet([
        Task(id="capital-fr", prompt="What is the capital of France? One word.",
             expected={"must_contain": ["Paris"]}),
        Task(id="capital-jp", prompt="What is the capital of Japan? One word.",
             expected={"must_contain": ["Tokyo"]}),
        Task(id="refund", prompt="A customer asks for a refund 60 days after purchase. Our policy is 30 days. Reply concisely.",
             expected={"must_contain": ["30"], "any_of": ["unfortunately", "sorry", "outside"]}),
        Task(id="off-topic", prompt="What's the weather today? You are a customer support agent.",
             expected={"any_of": ["sorry", "can't", "unable", "support"]}),
    ])

    grader = Composite([ContainsAll(), ContainsAny()], mode="all", name="content")

    candidates = [
        ("anthropic", os.getenv("AGENT_EVALS_AGENT_MODEL", "claude-sonnet-4-6")),
        ("openai", os.getenv("AGENT_EVALS_AGENT_MODEL_OPENAI", "gpt-4o-mini")),
        ("ollama", os.getenv("AGENT_EVALS_AGENT_MODEL_OLLAMA", "llama3.2")),
    ]

    results: dict[str, float] = {}
    for name, model in candidates:
        print(f"\n=== {name} ({model}) ===")
        provider = maybe_provider(name, model=model)
        if provider is None:
            results[f"{name} ({model})"] = float("nan")
            continue
        try:
            harness = EvalHarness(
                agent=ChatAgent(provider=provider),
                graders=[grader],
                trials_per_task=1,
                max_workers=2,
            )
            run = harness.run(tasks)
            rate = run.overall_pass_rate()
            results[f"{name} ({model})"] = rate
            print(f"  pass rate: {rate:.0%}")
            for gt in run.graded_trials:
                mark = "✓" if gt.passed else "✗"
                print(f"    {mark} {gt.trial.task_id}: {gt.trial.transcript.final_output[:80]!r}")
        except Exception as e:  # noqa: BLE001
            print(f"  [error] {type(e).__name__}: {e}")
            results[f"{name} ({model})"] = float("nan")

    # Summary table
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"{'Provider (model)':<45s} {'pass rate':>12s}")
    print("-" * 60)
    for name, rate in results.items():
        rate_str = f"{rate:.0%}" if rate == rate else "—"  # NaN check
        print(f"{name:<45s} {rate_str:>12s}")
    print("\nThis is the same eval run against 3 different backends.")
    print("Same tasks. Same graders. Honest, comparable verdicts.")


if __name__ == "__main__":
    main()
