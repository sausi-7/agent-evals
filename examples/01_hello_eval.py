"""01 — Hello Eval.

The smallest possible end-to-end eval. One task, one grader, one model
call, one trial. About 25 lines of real code.

What you'll see:
- How a Task is defined.
- How an agent is just a callable returning a Transcript.
- How EvalHarness ties them together.

Read next: 02_string_graders.py for more grader varieties.
Requires: ANTHROPIC_API_KEY in your environment.
"""

from agent_evals import EvalHarness, Task
from agent_evals.agents import ChatAgent
from agent_evals.graders import ContainsAll


def main() -> None:
    tasks = [
        Task(
            id="capital-france",
            prompt="What is the capital of France? Answer with just the city name.",
            expected={"must_contain": ["Paris"]},
        ),
    ]

    harness = EvalHarness(
        agent=ChatAgent(),
        graders=[ContainsAll()],
        trials_per_task=1,
    )
    result = harness.run(tasks)

    print(result.summary())
    for gt in result.graded_trials:
        print(f"\nTask {gt.trial.task_id} → {'PASS' if gt.passed else 'FAIL'}")
        print(f"  output: {gt.trial.transcript.final_output!r}")
        for g in gt.grades:
            print(f"  grader {g.grader_name}: {g.rationale}")


if __name__ == "__main__":
    main()
