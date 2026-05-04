"""Harness integration tests using a fake agent (no API key needed)."""

from agent_evals.graders import ExactMatch
from agent_evals.harness import EvalHarness
from agent_evals.tasks import Task, TaskSet, Transcript


def fake_agent_answers_yes(task: Task) -> Transcript:
    return Transcript(final_output="yes")


def fake_agent_echoes(task: Task) -> Transcript:
    return Transcript(final_output=task.expected.get("answer", ""))


def fake_agent_crashes(task: Task) -> Transcript:
    raise RuntimeError("boom")


def test_harness_basic_pass():
    tasks = TaskSet([Task(id=f"t{i}", prompt="say yes", expected={"answer": "yes"}) for i in range(3)])
    harness = EvalHarness(agent=fake_agent_answers_yes, graders=[ExactMatch()], trials_per_task=2, max_workers=2)
    result = harness.run(tasks)
    assert result.overall_pass_rate() == 1.0
    assert len(result.graded_trials) == 6


def test_harness_records_failures():
    tasks = TaskSet([Task(id="t", prompt="?", expected={"answer": "no"})])
    harness = EvalHarness(agent=fake_agent_answers_yes, graders=[ExactMatch()], trials_per_task=1)
    result = harness.run(tasks)
    assert result.overall_pass_rate() == 0.0


def test_harness_handles_agent_crash():
    tasks = TaskSet([Task(id="t", prompt="?", expected={"answer": "x"})])
    harness = EvalHarness(agent=fake_agent_crashes, graders=[ExactMatch()], trials_per_task=1)
    result = harness.run(tasks)
    gt = result.graded_trials[0]
    assert not gt.passed
    assert "boom" in gt.trial.transcript.error
    assert all("agent error" in g.rationale for g in gt.grades)


def test_harness_persists_jsonl(tmp_path):
    tasks = TaskSet([Task(id="t", prompt="?", expected={"answer": "yes"})])
    harness = EvalHarness(
        agent=fake_agent_answers_yes,
        graders=[ExactMatch()],
        trials_per_task=2,
        run_dir=tmp_path,
    )
    harness.run(tasks)
    files = list(tmp_path.glob("run-*.jsonl"))
    assert len(files) == 1
    lines = files[0].read_text().strip().splitlines()
    assert len(lines) == 2  # one line per graded trial


def test_taskset_jsonl_round_trip(tmp_path):
    p = tmp_path / "tasks.jsonl"
    original = TaskSet([
        Task(id="a", prompt="p1", expected={"answer": "x"}, tags=["easy"]),
        Task(id="b", prompt="p2", expected={"answer": "y"}, tags=["hard"]),
    ])
    original.to_jsonl(p)
    reloaded = TaskSet.from_jsonl(p)
    assert len(reloaded) == 2
    assert reloaded[1].tags == ["hard"]
