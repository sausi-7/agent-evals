"""Task, TaskSet, Trial, and Transcript — the core data shapes.

A Task is one test case. A TaskSet is a bag of them. A Trial is one
attempt at a Task. A Transcript is the record of what happened during
a Trial.

Everything is a pydantic model so it serializes cleanly to JSONL.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator, Literal

from pydantic import BaseModel, Field


class Task(BaseModel):
    """One test case. The fields beyond `id` and `prompt` are free-form —
    graders pull from `expected` and `metadata` whatever they need."""

    id: str
    prompt: str
    expected: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)


class Message(BaseModel):
    """One entry in a transcript. Mirrors Anthropic's message shape but
    flattened so JSON serialization is trivial."""

    role: Literal["system", "user", "assistant", "tool"]
    content: str
    tool_name: str | None = None
    tool_input: dict[str, Any] | None = None
    tool_result: str | None = None


class Transcript(BaseModel):
    """The full record of a single trial."""

    messages: list[Message] = Field(default_factory=list)
    final_output: str = ""
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)
    error: str | None = None
    latency_ms: float | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None
    cached_tokens: int | None = None

    def append(self, message: Message) -> None:
        self.messages.append(message)
        if message.tool_name is not None:
            self.tool_calls.append({
                "name": message.tool_name,
                "input": message.tool_input,
                "result": message.tool_result,
            })

    def tool_names(self) -> list[str]:
        return [tc["name"] for tc in self.tool_calls]


class Trial(BaseModel):
    """One attempt at a Task by an agent."""

    task_id: str
    trial_index: int
    transcript: Transcript


class TaskSet:
    """An iterable bag of Tasks with JSONL load/save."""

    def __init__(self, tasks: list[Task]):
        self.tasks = tasks

    def __iter__(self) -> Iterator[Task]:
        return iter(self.tasks)

    def __len__(self) -> int:
        return len(self.tasks)

    def __getitem__(self, idx: int) -> Task:
        return self.tasks[idx]

    @classmethod
    def from_jsonl(cls, path: str | Path) -> "TaskSet":
        path = Path(path)
        tasks = [Task.model_validate_json(line) for line in path.read_text().splitlines() if line.strip()]
        return cls(tasks)

    def to_jsonl(self, path: str | Path) -> None:
        path = Path(path)
        path.write_text("\n".join(t.model_dump_json() for t in self.tasks) + "\n")

    def filter(self, *, tag: str | None = None) -> "TaskSet":
        if tag is None:
            return self
        return TaskSet([t for t in self.tasks if tag in t.tags])
