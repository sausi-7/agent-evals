"""Outcome verification grader.

Outcome graders ask: "did the world end up in the right state?", separate
from what the agent claims in the transcript. The classic example: an
agent says "I filed the report" — does the file actually exist?

You provide a `check` callable that takes the task and returns (passed, rationale).
This file is short on purpose; the real work happens in the callable you
hand it.
"""

from __future__ import annotations

from typing import Callable

from agent_evals.graders.base import BaseGrader, GradeResult
from agent_evals.tasks import Task, Transcript

OutcomeCheckFn = Callable[[Task, Transcript], tuple[bool, str]]


class OutcomeCheck(BaseGrader):
    """Wraps a user-supplied check function.

    Example:
        def db_has_refund(task, transcript):
            row = db.query("SELECT * FROM refunds WHERE order_id = ?", task.expected["order_id"])
            return (row is not None, f"row found: {row}")

        grader = OutcomeCheck(db_has_refund, name="refund_in_db")
    """

    name = "outcome_check"

    def __init__(self, check: OutcomeCheckFn, name: str | None = None):
        super().__init__(name=name)
        self.check = check

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        try:
            passed, rationale = self.check(task, transcript)
        except Exception as e:  # noqa: BLE001 — we want to capture any error in user code
            return GradeResult(
                grader_name=self.name,
                passed=False,
                score=0.0,
                rationale=f"outcome check raised {type(e).__name__}: {e}",
            )
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=1.0 if passed else 0.0,
            rationale=rationale,
        )
