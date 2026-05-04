"""The eval harness — the loop that ties tasks, agents, and graders together.

Deliberately simple. No DAGs, no plugins, no decorators. Read it top to
bottom in one sitting. If you outgrow it, you'll know exactly what to
replace.

Usage:

    harness = EvalHarness(
        agent=my_agent_callable,
        graders=[ExactMatch(), LLMJudge(rubric=...)],
        trials_per_task=3,
    )
    result = harness.run(task_set)
    print(result.summary())
"""

from __future__ import annotations

import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable, Iterable

from pydantic import BaseModel, Field
from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn, TimeRemainingColumn

from agent_evals.graders.base import GradeResult, Grader
from agent_evals.store import append_jsonl
from agent_evals.tasks import Task, TaskSet, Transcript, Trial

AgentCallable = Callable[[Task], Transcript]


class GradedTrial(BaseModel):
    trial: Trial
    grades: list[GradeResult]

    @property
    def passed(self) -> bool:
        return all(g.passed for g in self.grades)


class RunResult(BaseModel):
    """Aggregated results from one harness run."""

    graded_trials: list[GradedTrial] = Field(default_factory=list)

    def by_task(self) -> dict[str, list[GradedTrial]]:
        out: dict[str, list[GradedTrial]] = {}
        for gt in self.graded_trials:
            out.setdefault(gt.trial.task_id, []).append(gt)
        return out

    def task_pass_rates(self) -> dict[str, float]:
        return {
            task_id: sum(t.passed for t in trials) / len(trials)
            for task_id, trials in self.by_task().items()
        }

    def overall_pass_rate(self) -> float:
        if not self.graded_trials:
            return 0.0
        return sum(t.passed for t in self.graded_trials) / len(self.graded_trials)

    def summary(self) -> str:
        lines = [
            f"trials: {len(self.graded_trials)}",
            f"tasks: {len(self.by_task())}",
            f"overall pass rate: {self.overall_pass_rate():.1%}",
        ]
        return "\n".join(lines)


class EvalHarness:
    def __init__(
        self,
        agent: AgentCallable,
        graders: list[Grader],
        trials_per_task: int = 1,
        max_workers: int = 4,
        run_dir: str | Path | None = None,
        console: Console | None = None,
    ):
        if not graders:
            raise ValueError("at least one grader is required")
        self.agent = agent
        self.graders = graders
        self.trials_per_task = trials_per_task
        self.max_workers = max_workers
        self.run_dir = Path(run_dir) if run_dir else None
        self.console = console or Console()

    def run(self, tasks: Iterable[Task] | TaskSet) -> RunResult:
        task_list = list(tasks)
        plan: list[tuple[Task, int]] = [
            (task, i) for task in task_list for i in range(self.trials_per_task)
        ]

        result = RunResult()
        run_path = self._run_path()

        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TimeRemainingColumn(),
            console=self.console,
        ) as progress:
            pbar = progress.add_task("running trials", total=len(plan))
            with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
                futures = {
                    pool.submit(self._run_one, task, idx): (task, idx)
                    for task, idx in plan
                }
                for fut in as_completed(futures):
                    graded = fut.result()
                    result.graded_trials.append(graded)
                    if run_path is not None:
                        append_jsonl(run_path, graded.model_dump())
                    progress.advance(pbar)

        return result

    def _run_one(self, task: Task, trial_index: int) -> GradedTrial:
        start = time.perf_counter()
        try:
            transcript = self.agent(task)
        except Exception as e:  # noqa: BLE001 — record agent crashes as trial failures
            transcript = Transcript(
                final_output="",
                error=f"{type(e).__name__}: {e}\n{traceback.format_exc()}",
            )
        if transcript.latency_ms is None:
            transcript.latency_ms = (time.perf_counter() - start) * 1000

        trial = Trial(task_id=task.id, trial_index=trial_index, transcript=transcript)
        if transcript.error:
            grades = [
                GradeResult(grader_name=g.name, passed=False, score=0.0, rationale=f"agent error: {transcript.error[:200]}")
                for g in self.graders
            ]
        else:
            grades = [g.grade(task, transcript) for g in self.graders]
        return GradedTrial(trial=trial, grades=grades)

    def _run_path(self) -> Path | None:
        if self.run_dir is None:
            return None
        self.run_dir.mkdir(parents=True, exist_ok=True)
        ts = time.strftime("%Y%m%d-%H%M%S")
        return self.run_dir / f"run-{ts}.jsonl"
