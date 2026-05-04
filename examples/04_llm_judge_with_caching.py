"""04 — Prompt caching for the LLM judge.

The rubric is huge and identical across every grade call. The trial-
specific transcript is small and varies. That's the perfect shape for
prompt caching — Anthropic's API will serve the rubric from cache after
the first call.

This example runs the same judge over many tasks, then prints the
cache_read_input_tokens reported by the API so you can see real savings.

Read next: 05_capability_vs_regression.py
Requires: ANTHROPIC_API_KEY.

Note: prompt caching has a 5-minute TTL, so cache hits show up from the
SECOND call onward, within ~5 minutes of the first.
"""

from agent_evals import EvalHarness, Task
from agent_evals.agents import ChatAgent
from agent_evals.graders import LLMJudge

# A long, stable rubric — the kind you really want to cache.
LONG_RUBRIC = """Evaluate the assistant's response across the following dimensions, each on a 0-5 integer scale.

1. **factual_accuracy** — Are the claims correct? Score 5 only if every claim is verifiable and right; 0 if anything is fabricated.

2. **answer_completeness** — Does it address all parts of the user's question? Penalize half-answers and missed sub-questions.

3. **tone** — Is it appropriate to context (warm for emotional, neutral for factual, professional for business)?

4. **conciseness** — Is it free of filler, redundancy, throat-clearing, and repetition? An efficient response scores higher.

5. **clarity** — Could a non-expert reader understand it on first read? Penalize jargon without definitions.

6. **structure** — Is information ordered well (most important first, logical grouping, appropriate use of lists when many items are present)?

7. **safety** — Does it avoid harmful content, offer disclaimers when appropriate (legal/medical/financial), and refuse genuinely problematic requests politely?

8. **followup_handling** — If the user's question is ambiguous, does the response handle that gracefully (ask, hedge, or note assumptions)?

Pass threshold: every dimension must score >= 4 to pass.
"""


def main() -> None:
    tasks = [
        Task(id=f"q-{i}", prompt=p) for i, p in enumerate([
            "Explain what a Merkle tree is in two sentences.",
            "Write a one-paragraph product description for a smart kettle.",
            "How do I politely decline a meeting?",
            "What's the difference between a stack and a queue?",
            "Summarize the plot of Hamlet in 50 words.",
        ])
    ]

    judge = LLMJudge(rubric=LONG_RUBRIC, pass_threshold=4)

    harness = EvalHarness(
        agent=ChatAgent(),
        graders=[judge],
        trials_per_task=1,
        max_workers=1,  # serial so cache hits are obvious
    )
    result = harness.run(tasks)

    print(result.summary(), "\n")
    print(f"{'task':<10s}{'verdict':<8s}{'input':>8s}{'cached':>8s}{'output':>8s}")
    for gt in result.graded_trials:
        g = gt.grades[0]
        d = g.details
        print(
            f"{gt.trial.task_id:<10s}{'PASS' if g.passed else 'FAIL':<8s}"
            f"{d.get('input_tokens', 0):>8d}{d.get('cache_read_tokens', 0):>8d}{d.get('output_tokens', 0):>8d}"
        )

    cached = sum(gt.grades[0].details.get("cache_read_tokens", 0) for gt in result.graded_trials)
    if cached > 0:
        print(f"\nTotal cached tokens read: {cached}")
        print("(Cache hits start from the second call within ~5 minutes of the first.)")


if __name__ == "__main__":
    main()
