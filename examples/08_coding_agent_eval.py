"""08 — Coding agent: graded by running unit tests.

The agent writes Python; the grader executes the code in a subprocess
along with the task's assertions. Pass = all assertions hold.

This is the "deterministic graders are natural for software" pattern
from the Anthropic article. The grader is just a Python `subprocess`.

Read next: 09_pass_at_k_demo.py
Requires: ANTHROPIC_API_KEY.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from agent_evals import EvalHarness, Task, TaskSet, Transcript
from agent_evals.agents import CodingAgent
from agent_evals.graders.base import BaseGrader, GradeResult


class RunPyTests(BaseGrader):
    """Writes the agent's code + the task's tests to a tmp file, runs it, returns pass/fail."""

    name = "run_py_tests"

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        code = transcript.final_output
        tests = task.expected.get("tests", [])
        if not code:
            return GradeResult(grader_name=self.name, passed=False, score=0.0, rationale="agent produced no code")

        script = code + "\n\n# --- tests ---\n" + "\n".join(tests) + "\nprint('OK')\n"
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write(script)
            path = Path(f.name)
        try:
            proc = subprocess.run(
                [sys.executable, str(path)],
                capture_output=True,
                text=True,
                timeout=10,
            )
        except subprocess.TimeoutExpired:
            return GradeResult(grader_name=self.name, passed=False, score=0.0, rationale="timeout")
        finally:
            path.unlink(missing_ok=True)

        passed = proc.returncode == 0 and "OK" in proc.stdout
        rationale = "all tests pass" if passed else (proc.stderr.strip().splitlines()[-1] if proc.stderr else "tests failed")
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=1.0 if passed else 0.0,
            rationale=rationale[:300],
            details={"stdout": proc.stdout, "stderr": proc.stderr[:1000]},
        )


def main() -> None:
    here = Path(__file__).parent
    tasks = TaskSet.from_jsonl(here.parent / "datasets" / "coding_tasks.jsonl")
    # Subsample for cost control.
    subset = TaskSet([tasks[i] for i in range(min(5, len(tasks)))])

    harness = EvalHarness(
        agent=CodingAgent(),
        graders=[RunPyTests()],
        trials_per_task=1,
        max_workers=2,
    )
    result = harness.run(subset)
    print(result.summary())
    for gt in result.graded_trials:
        print(f"  {gt.trial.task_id}: {'PASS' if gt.passed else 'FAIL'} — {gt.grades[0].rationale}")


if __name__ == "__main__":
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY to run this example.")
        raise SystemExit(0)
    main()
