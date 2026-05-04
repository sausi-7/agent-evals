"""07 — Research agent: search → synthesize, with groundedness grading.

The agent has one tool, `search`, over a tiny in-memory corpus. We grade
on three dimensions:
- Did it call search? (tool_call_check)
- Does the answer contain the expected fact? (contains_all)
- Did it cite the right doc IDs? (regex_match for [doc-id] pattern)

Read next: 08_coding_agent_eval.py
Requires: ANTHROPIC_API_KEY.
"""

import os

from agent_evals import EvalHarness, Task
from agent_evals.agents.research_agent import ResearchAgent
from agent_evals.graders import Composite, ContainsAll, RegexMatch, ToolCallCheck

CORPUS = {
    "france": "France is a country in Europe. Its capital is Paris. The population is about 68 million.",
    "japan": "Japan is an island nation in East Asia. Its capital is Tokyo. The population is about 125 million.",
    "brazil": "Brazil is the largest country in South America. The capital is Brasília. Most spoken language: Portuguese.",
    "egypt": "Egypt is in northeastern Africa. Capital: Cairo. The Nile flows through it.",
}


def main() -> None:
    tasks = [
        Task(
            id="france-capital",
            prompt="What is the capital of France? Cite your source like [doc-id].",
            expected={"must_contain": ["Paris"], "doc_id_pattern": r"\[france\]"},
        ),
        Task(
            id="japan-pop",
            prompt="What is the approximate population of Japan? Cite your source.",
            expected={"must_contain": ["125 million"], "doc_id_pattern": r"\[japan\]"},
        ),
        Task(
            id="brazil-language",
            prompt="What is the most spoken language in Brazil? Cite your source.",
            expected={"must_contain": ["Portuguese"], "doc_id_pattern": r"\[brazil\]"},
        ),
    ]

    grader = Composite([
        ToolCallCheck(required=["search"]),
        ContainsAll(),
        RegexMatch("", expected_field="doc_id_pattern"),
    ], mode="all", name="grounded_answer")

    harness = EvalHarness(
        agent=ResearchAgent(corpus=CORPUS),
        graders=[grader],
        trials_per_task=1,
        max_workers=2,
    )
    result = harness.run(tasks)
    print(result.summary())
    for gt in result.graded_trials:
        print(f"\n{'PASS' if gt.passed else 'FAIL'}  {gt.trial.task_id}")
        print(f"  output: {gt.trial.transcript.final_output[:200]}")
        print(f"  tools called: {gt.trial.transcript.tool_names()}")
        for g in gt.grades:
            print(f"  composite score={g.score:.2f}  {g.rationale}")


if __name__ == "__main__":
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY to run this example.")
        raise SystemExit(0)
    main()
