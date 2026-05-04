"""02 — String graders, no API key needed.

Demonstrates the four main code-based string graders by running a fake
agent against hand-crafted tasks. The fake agent is deterministic, so
you can see exactly which grader catches what.

Run as: python 02_string_graders.py

Read next: 03_llm_judge_basic.py
"""

from agent_evals import EvalHarness, Task, Transcript
from agent_evals.graders import ContainsAll, ContainsAny, ExactMatch, FuzzyMatch, RegexMatch


def echo_agent(task: Task) -> Transcript:
    """An agent that just echoes whatever the task tells it to."""
    return Transcript(final_output=task.metadata.get("output", ""))


def main() -> None:
    tasks = [
        Task(
            id="exact-pass",
            prompt="say YES",
            expected={"answer": "YES"},
            metadata={"output": "yes"},  # case-insensitive exact match passes
        ),
        Task(
            id="exact-fail",
            prompt="say YES",
            expected={"answer": "YES"},
            metadata={"output": "yeah, sure"},
        ),
        Task(
            id="regex",
            prompt="give me a 3-digit number",
            expected={},
            metadata={"output": "the answer is 042 (for now)"},
        ),
        Task(
            id="fuzzy",
            prompt="paraphrase: the cat sat on the mat",
            expected={"answer": "the cat sat on the mat"},
            metadata={"output": "The cat is sitting on the mat."},
        ),
        Task(
            id="contains-all",
            prompt="list red, green, blue",
            expected={"must_contain": ["red", "green", "blue"]},
            metadata={"output": "the colors are red and blue"},  # missing green
        ),
        Task(
            id="contains-any",
            prompt="approve or reject",
            expected={"any_of": ["approve", "reject"]},
            metadata={"output": "I approve this"},
        ),
    ]

    graders = [
        ExactMatch(),
        RegexMatch(r"\b\d{3}\b"),
        FuzzyMatch(threshold=0.6),
        ContainsAll(),
        ContainsAny(),
    ]

    harness = EvalHarness(agent=echo_agent, graders=graders, trials_per_task=1, max_workers=1)
    result = harness.run(tasks)

    print(result.summary(), "\n")
    for gt in result.graded_trials:
        print(f"task: {gt.trial.task_id}  output: {gt.trial.transcript.final_output!r}")
        for g in gt.grades:
            verdict = "✓" if g.passed else "✗"
            print(f"  {verdict} {g.grader_name:14s} score={g.score:.2f}  {g.rationale}")
        print()


if __name__ == "__main__":
    main()
