"""Transcript-inspection graders.

These check what the agent did, not what it said. Two flavors:

- `ToolCallCheck`: "did this tool get called (or not called)?"
- `ToolCallSequenceCheck`: "did these tools get called in this order?"

A warning from the Anthropic article we share: don't enforce a specific
sequence of tool calls unless the order is genuinely required. Models
often find creative valid orderings; over-specifying punishes correct
solutions.
"""

from __future__ import annotations

from agent_evals.graders.base import BaseGrader, GradeResult
from agent_evals.tasks import Task, Transcript


class ToolCallCheck(BaseGrader):
    """Checks for the presence (or absence) of specific tool calls."""

    name = "tool_call_check"

    def __init__(
        self,
        required: list[str] | None = None,
        forbidden: list[str] | None = None,
        name: str | None = None,
    ):
        super().__init__(name=name)
        self.required = required or []
        self.forbidden = forbidden or []

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        called = transcript.tool_names()
        missing = [t for t in self.required if t not in called]
        unexpected = [t for t in self.forbidden if t in called]
        passed = not missing and not unexpected
        score = 1.0 if passed else max(0.0, 1.0 - 0.5 * (len(missing) + len(unexpected)))
        rationale_parts = []
        if missing:
            rationale_parts.append(f"missing required tools: {missing}")
        if unexpected:
            rationale_parts.append(f"called forbidden tools: {unexpected}")
        if not rationale_parts:
            rationale_parts.append(f"all required tools called: {self.required or '(none)'}")
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=score,
            rationale="; ".join(rationale_parts),
            details={"called": called, "missing": missing, "forbidden_hit": unexpected},
        )


class ToolCallSequenceCheck(BaseGrader):
    """Checks tool calls appear in the given order (other tools may interleave)."""

    name = "tool_call_sequence"

    def __init__(self, sequence: list[str], name: str | None = None):
        super().__init__(name=name)
        self.sequence = sequence

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        called = transcript.tool_names()
        idx = 0
        for name in called:
            if idx < len(self.sequence) and name == self.sequence[idx]:
                idx += 1
        passed = idx == len(self.sequence)
        score = idx / len(self.sequence) if self.sequence else 1.0
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=score,
            rationale=f"matched {idx}/{len(self.sequence)} of required sequence",
            details={"sequence": self.sequence, "called": called},
        )
