"""The Grader protocol and the GradeResult shape.

Every grader is just an object with a `grade(task, transcript) -> GradeResult`
method. That's the whole interface. Build new graders by subclassing
`Grader` or just by implementing the protocol.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field

from agent_evals.tasks import Task, Transcript


class GradeResult(BaseModel):
    """The verdict from a single grader on a single trial."""

    grader_name: str
    passed: bool
    score: float = Field(ge=0.0, le=1.0)  # 0.0 = fail, 1.0 = full pass; partial credit allowed
    rationale: str = ""
    details: dict[str, Any] = Field(default_factory=dict)


@runtime_checkable
class Grader(Protocol):
    """Implement this protocol or subclass `BaseGrader`."""

    name: str

    def grade(self, task: Task, transcript: Transcript) -> GradeResult: ...


class BaseGrader:
    """Convenience base class — sets a default `name` from the class name.

    Subclasses must implement `grade`.
    """

    name: str = "base"

    def __init__(self, name: str | None = None):
        if name is not None:
            self.name = name
        elif self.name == "base":
            self.name = type(self).__name__

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:  # pragma: no cover
        raise NotImplementedError
