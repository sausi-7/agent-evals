"""09 — pass@k vs pass^k on a stochastic task. No API key required.

We simulate a non-deterministic agent that succeeds with probability p.
Run N trials per task, then compute pass@k and pass^k from observed
success counts. Watch how the two metrics tell opposite stories as k grows.

Read next: 10_calibrating_judge_to_human.py
"""

from __future__ import annotations

import random

from agent_evals import EvalHarness, Task, Transcript
from agent_evals.graders import ContainsAll
from agent_evals.metrics import pass_at_k, pass_pow_k

random.seed(42)


def stochastic_agent(success_rate: float):
    def agent(task: Task) -> Transcript:
        if random.random() < success_rate:
            return Transcript(final_output="Paris is the capital of France")
        return Transcript(final_output="not sure")

    return agent


def main() -> None:
    task = Task(id="capital", prompt="capital of France", expected={"must_contain": ["Paris"]})

    print(f"{'p':>5s}{'n':>4s}{'c':>4s}{'pass@1':>8s}{'pass@5':>8s}{'pass@10':>9s}{'pass^1':>8s}{'pass^5':>8s}{'pass^10':>9s}")
    print("-" * 64)

    for p in [0.3, 0.5, 0.7, 0.9]:
        n = 20
        harness = EvalHarness(
            agent=stochastic_agent(p),
            graders=[ContainsAll()],
            trials_per_task=n,
            max_workers=1,
        )
        result = harness.run([task])
        c = sum(t.passed for t in result.graded_trials)
        print(
            f"{p:>5.1f}{n:>4d}{c:>4d}"
            f"{pass_at_k(n, c, 1):>8.2f}{pass_at_k(n, c, 5):>8.2f}{pass_at_k(n, c, 10):>9.2f}"
            f"{pass_pow_k(n, c, 1):>8.2f}{pass_pow_k(n, c, 5):>8.2f}{pass_pow_k(n, c, 10):>9.2f}"
        )

    print("\nTakeaway: same agent, same task, very different verdicts depending on which metric you optimize for.")
    print("  pass@k goes UP with k → 'I just need it to work once.'")
    print("  pass^k goes DOWN with k → 'It has to work every time.'")


if __name__ == "__main__":
    main()
