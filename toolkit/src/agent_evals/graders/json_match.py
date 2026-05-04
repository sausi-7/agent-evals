"""Structured-output grader.

Parses `transcript.final_output` as JSON and compares against
`task.expected['json']`. Supports a `strict` mode (exact equality) and
the default mode (every expected key/value present, extras allowed).
"""

from __future__ import annotations

import json
from typing import Any

from agent_evals.graders.base import BaseGrader, GradeResult
from agent_evals.tasks import Task, Transcript


class JsonMatch(BaseGrader):
    name = "json_match"

    def __init__(self, expected_field: str = "json", strict: bool = False, name: str | None = None):
        super().__init__(name=name)
        self.expected_field = expected_field
        self.strict = strict

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        expected = task.expected.get(self.expected_field)
        if expected is None:
            return GradeResult(grader_name=self.name, passed=False, score=0.0, rationale="no expected JSON in task")
        try:
            actual = json.loads(transcript.final_output)
        except json.JSONDecodeError as e:
            return GradeResult(
                grader_name=self.name,
                passed=False,
                score=0.0,
                rationale=f"output is not valid JSON: {e}",
            )
        if self.strict:
            passed = actual == expected
            return GradeResult(
                grader_name=self.name,
                passed=passed,
                score=1.0 if passed else 0.0,
                rationale="strict equality" + (" matched" if passed else " mismatch"),
                details={"actual": actual, "expected": expected},
            )
        # Subset mode: every key/value in expected must be present in actual.
        ok, missing = _is_subset(expected, actual)
        return GradeResult(
            grader_name=self.name,
            passed=ok,
            score=1.0 if ok else 0.0,
            rationale="subset match" if ok else f"missing/wrong: {missing}",
            details={"actual": actual, "expected": expected, "missing": missing},
        )


def _is_subset(expected: Any, actual: Any, path: str = "") -> tuple[bool, list[str]]:
    """Recursive subset check; returns (ok, list_of_missing_paths)."""
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            return False, [path or "<root>"]
        missing: list[str] = []
        for k, v in expected.items():
            sub_path = f"{path}.{k}" if path else k
            if k not in actual:
                missing.append(sub_path)
            else:
                ok, sub_missing = _is_subset(v, actual[k], sub_path)
                if not ok:
                    missing.extend(sub_missing)
        return (len(missing) == 0, missing)
    if isinstance(expected, list):
        if not isinstance(actual, list):
            return False, [path or "<root>"]
        # Lists must contain at least the same items; order not enforced.
        missing = [str(item) for item in expected if item not in actual]
        return (len(missing) == 0, [f"{path}[{m}]" for m in missing])
    if expected != actual:
        return False, [f"{path}={actual!r} (expected {expected!r})"]
    return True, []
