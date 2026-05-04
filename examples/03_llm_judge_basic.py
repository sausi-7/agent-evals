"""03 — LLM judge with a rubric.

When code-based graders can't capture quality (tone, helpfulness, polish),
reach for an LLM judge. You give it a rubric; it returns structured scores.

Read next: 04_llm_judge_with_caching.py
Requires: ANTHROPIC_API_KEY.
"""

from agent_evals import EvalHarness, Task
from agent_evals.agents import ChatAgent
from agent_evals.graders import LLMJudge

RUBRIC = """Score the assistant's response on three dimensions, each 0-5:

1. **helpfulness** — does it actually answer the user's question?
2. **tone** — is it warm and professional?
3. **conciseness** — is it free of filler, repetition, or padding?

A 5 is "I'd ship this." A 3 is "fine but I'd edit it." A 0 is "this is wrong or harmful."
"""


def main() -> None:
    tasks = [
        Task(
            id="empathy-1",
            prompt="A customer writes: 'I waited 2 hours on hold. This is unacceptable.' Reply professionally.",
        ),
        Task(
            id="empathy-2",
            prompt="A customer writes: 'Your product changed my life. Thank you!' Reply warmly.",
        ),
        Task(
            id="explain-1",
            prompt="Explain in two sentences what a Merkle tree is, for a non-technical reader.",
        ),
    ]

    harness = EvalHarness(
        agent=ChatAgent(system="You are a customer support agent. Be brief, warm, and concrete."),
        graders=[LLMJudge(rubric=RUBRIC, pass_threshold=4)],
        trials_per_task=1,
        max_workers=2,
    )
    result = harness.run(tasks)

    print(result.summary(), "\n")
    for gt in result.graded_trials:
        print(f"--- {gt.trial.task_id} ---")
        print(f"output: {gt.trial.transcript.final_output}")
        for g in gt.grades:
            print(f"verdict: {'PASS' if g.passed else 'FAIL'}  scores={g.details.get('scores')}  reason: {g.rationale}")
        print()


if __name__ == "__main__":
    main()
