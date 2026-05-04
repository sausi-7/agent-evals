"""11 — Full eval suite end-to-end with HTML report.

Loads the support QA dataset, runs the chat agent against it, grades
with composite (string + LLM judge), persists results to JSONL, and
produces a self-contained HTML report you can open in a browser.

Read next: nothing — you've finished the example track. Go build your own.
Requires: ANTHROPIC_API_KEY.
"""

from __future__ import annotations

import os
from pathlib import Path

from agent_evals import EvalHarness, TaskSet
from agent_evals.agents import ChatAgent
from agent_evals.graders import Composite, ContainsAll, ContainsAny, LLMJudge
from agent_evals.reports import write_html_report

TONE_RUBRIC = """Score the response on:
1. tone — warm and professional (0-5)
2. correctness — answers the question correctly (0-5)
3. conciseness — no filler or padding (0-5)

Pass threshold: every dimension >= 3."""


def main() -> None:
    here = Path(__file__).parent
    tasks = TaskSet.from_jsonl(here.parent / "datasets" / "support_qa.jsonl")
    # Subsample to ~10 for cost control on the demo.
    subset = TaskSet([t for t in tasks][:10])

    grader = Composite(
        [
            Composite([ContainsAll(), ContainsAny()], mode="all", name="content_check"),
            LLMJudge(rubric=TONE_RUBRIC, pass_threshold=3),
        ],
        mode="all",
        name="content_and_tone",
    )

    runs_dir = here.parent / "runs"
    reports_dir = here.parent / "reports"

    harness = EvalHarness(
        agent=ChatAgent(system="You are a customer support agent. Be brief, warm, and concrete."),
        graders=[grader],
        trials_per_task=1,
        max_workers=4,
        run_dir=runs_dir,
    )
    result = harness.run(subset)
    print(result.summary())

    report_path = write_html_report(result, reports_dir / "latest.html")
    print(f"\nHTML report: {report_path}")


if __name__ == "__main__":
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY to run this example.")
        raise SystemExit(0)
    main()
