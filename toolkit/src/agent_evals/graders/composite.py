"""Compose graders with AND, OR, and weighted-sum logic.

Most real evals need multiple graders per task: "is the JSON valid AND
does it contain the right answer AND was the search tool called?".
These composites are how you express that.
"""

from __future__ import annotations

from agent_evals.graders.base import BaseGrader, Grader, GradeResult
from agent_evals.tasks import Task, Transcript


class Composite(BaseGrader):
    """Run a list of graders. The composite passes iff `mode` says so.

    `mode="all"` — passes iff every grader passed (logical AND).
    `mode="any"` — passes iff at least one grader passed (logical OR).
    `mode="majority"` — passes iff > half of graders passed.

    Score is always the mean of child scores so you get partial credit.
    """

    name = "composite"

    def __init__(
        self,
        graders: list[Grader],
        mode: str = "all",
        name: str | None = None,
    ):
        super().__init__(name=name)
        if mode not in {"all", "any", "majority"}:
            raise ValueError(f"unknown mode {mode!r}")
        self.graders = graders
        self.mode = mode

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        results = [g.grade(task, transcript) for g in self.graders]
        passes = [r.passed for r in results]
        if self.mode == "all":
            passed = all(passes)
        elif self.mode == "any":
            passed = any(passes)
        else:  # majority
            passed = sum(passes) > len(passes) / 2
        avg_score = sum(r.score for r in results) / len(results) if results else 0.0
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=avg_score,
            rationale=f"mode={self.mode} pass_count={sum(passes)}/{len(passes)}",
            details={"children": [r.model_dump() for r in results]},
        )


class WeightedGrader(BaseGrader):
    """Weighted average of child graders' scores.

    `pairs` is `[(grader, weight), ...]`. Pass iff weighted score >= threshold.
    """

    name = "weighted"

    def __init__(
        self,
        pairs: list[tuple[Grader, float]],
        threshold: float = 0.7,
        name: str | None = None,
    ):
        super().__init__(name=name)
        if not pairs:
            raise ValueError("pairs cannot be empty")
        if any(w < 0 for _, w in pairs):
            raise ValueError("weights must be non-negative")
        self.pairs = pairs
        self.threshold = threshold
        total = sum(w for _, w in pairs)
        if total == 0:
            raise ValueError("weights sum to zero")
        self._normalizer = total

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        results = [(g.grade(task, transcript), w) for g, w in self.pairs]
        weighted_score = sum(r.score * w for r, w in results) / self._normalizer
        passed = weighted_score >= self.threshold
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=weighted_score,
            rationale=f"weighted_score={weighted_score:.2f} threshold={self.threshold}",
            details={"children": [{"weight": w, **r.model_dump()} for r, w in results]},
        )


# Convenience aliases used in examples and docs.
def AndGrader(graders: list[Grader], name: str | None = None) -> Composite:
    return Composite(graders, mode="all", name=name or "and")


def OrGrader(graders: list[Grader], name: str | None = None) -> Composite:
    return Composite(graders, mode="any", name=name or "or")
