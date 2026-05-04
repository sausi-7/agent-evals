"""Code-based string-matching graders.

These are the cheapest, fastest graders you can write. Reach for them first.
They become brittle when the agent's output has many valid forms — at that
point switch to `LLMJudge` for that dimension.
"""

from __future__ import annotations

import re

from rapidfuzz import fuzz

from agent_evals.graders.base import BaseGrader, GradeResult
from agent_evals.tasks import Task, Transcript


class ExactMatch(BaseGrader):
    """Pass iff `transcript.final_output.strip() == task.expected['answer']`."""

    name = "exact_match"

    def __init__(self, expected_field: str = "answer", case_sensitive: bool = False, name: str | None = None):
        super().__init__(name=name)
        self.expected_field = expected_field
        self.case_sensitive = case_sensitive

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        expected = str(task.expected.get(self.expected_field, ""))
        actual = transcript.final_output.strip()
        if not self.case_sensitive:
            expected, actual = expected.lower(), actual.lower()
        passed = expected == actual
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=1.0 if passed else 0.0,
            rationale=f"expected={expected!r} actual={actual!r}",
        )


class RegexMatch(BaseGrader):
    """Pass iff the regex is found in `transcript.final_output`."""

    name = "regex_match"

    def __init__(self, pattern: str, expected_field: str | None = None, name: str | None = None):
        super().__init__(name=name)
        self.pattern_str = pattern
        self.expected_field = expected_field
        self._compiled = re.compile(pattern) if expected_field is None else None

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        # Allow per-task patterns by reading from `task.expected[expected_field]`.
        if self.expected_field is not None:
            pattern = str(task.expected.get(self.expected_field, self.pattern_str))
            compiled = re.compile(pattern)
        else:
            assert self._compiled is not None
            compiled = self._compiled
            pattern = self.pattern_str
        match = compiled.search(transcript.final_output)
        passed = match is not None
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=1.0 if passed else 0.0,
            rationale=f"pattern={pattern!r} matched={passed}",
            details={"matched_text": match.group(0) if match else None},
        )


class FuzzyMatch(BaseGrader):
    """Partial credit by fuzzy ratio. Useful when the answer is paraphrased."""

    name = "fuzzy_match"

    def __init__(
        self,
        expected_field: str = "answer",
        threshold: float = 0.85,
        name: str | None = None,
    ):
        super().__init__(name=name)
        self.expected_field = expected_field
        self.threshold = threshold

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        expected = str(task.expected.get(self.expected_field, ""))
        actual = transcript.final_output.strip()
        ratio = fuzz.ratio(expected.lower(), actual.lower()) / 100.0
        passed = ratio >= self.threshold
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=ratio,
            rationale=f"fuzzy_ratio={ratio:.2f} threshold={self.threshold}",
        )


class ContainsAll(BaseGrader):
    """Pass iff every required substring appears. Score = fraction present."""

    name = "contains_all"

    def __init__(self, expected_field: str = "must_contain", name: str | None = None):
        super().__init__(name=name)
        self.expected_field = expected_field

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        required = task.expected.get(self.expected_field, [])
        if not required:
            return GradeResult(grader_name=self.name, passed=True, score=1.0, rationale="no requirements")
        text = transcript.final_output.lower()
        hits = [s for s in required if str(s).lower() in text]
        score = len(hits) / len(required)
        return GradeResult(
            grader_name=self.name,
            passed=len(hits) == len(required),
            score=score,
            rationale=f"{len(hits)}/{len(required)} required substrings present",
            details={"missing": [s for s in required if str(s).lower() not in text]},
        )


class ContainsAny(BaseGrader):
    """Pass iff at least one of the alternative substrings appears."""

    name = "contains_any"

    def __init__(self, expected_field: str = "any_of", name: str | None = None):
        super().__init__(name=name)
        self.expected_field = expected_field

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        alternatives = task.expected.get(self.expected_field, [])
        if not alternatives:
            return GradeResult(grader_name=self.name, passed=True, score=1.0, rationale="no alternatives provided")
        text = transcript.final_output.lower()
        hit = next((s for s in alternatives if str(s).lower() in text), None)
        passed = hit is not None
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=1.0 if passed else 0.0,
            rationale=f"matched={hit!r}" if passed else "no alternative matched",
        )
