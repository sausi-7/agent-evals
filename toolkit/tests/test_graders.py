"""Unit tests for the graders that don't require an API key."""

from agent_evals.graders import (
    ContainsAll,
    ContainsAny,
    ExactMatch,
    FuzzyMatch,
    JsonMatch,
    RegexMatch,
    ToolCallCheck,
    ToolCallSequenceCheck,
    Composite,
    WeightedGrader,
)
from agent_evals.graders.outcome import OutcomeCheck
from agent_evals.tasks import Task, Transcript


def _t(prompt: str = "p", **expected) -> Task:
    return Task(id="t", prompt=prompt, expected=expected)


def _tr(output: str = "", tool_calls: list[dict] | None = None) -> Transcript:
    return Transcript(final_output=output, tool_calls=tool_calls or [])


# --- ExactMatch ----------------------------------------------------------------

def test_exact_match_passes_case_insensitive():
    g = ExactMatch()
    res = g.grade(_t(answer="Yes"), _tr("yes"))
    assert res.passed and res.score == 1.0


def test_exact_match_strips_whitespace():
    g = ExactMatch()
    res = g.grade(_t(answer="hello"), _tr("  hello  "))
    assert res.passed


def test_exact_match_fails_on_mismatch():
    g = ExactMatch()
    res = g.grade(_t(answer="yes"), _tr("no"))
    assert not res.passed


# --- RegexMatch ----------------------------------------------------------------

def test_regex_match_finds_pattern():
    g = RegexMatch(r"\d+")
    res = g.grade(_t(), _tr("the count is 42 today"))
    assert res.passed
    assert res.details["matched_text"] == "42"


def test_regex_match_per_task_pattern():
    g = RegexMatch(r"", expected_field="pattern")
    res = g.grade(_t(pattern=r"^foo"), _tr("foo bar"))
    assert res.passed


# --- FuzzyMatch ----------------------------------------------------------------

def test_fuzzy_match_partial_credit():
    g = FuzzyMatch(threshold=0.7)
    res = g.grade(_t(answer="The quick brown fox"), _tr("Quick brown fox"))
    assert res.score > 0.7
    assert res.passed


def test_fuzzy_match_below_threshold():
    g = FuzzyMatch(threshold=0.95)
    res = g.grade(_t(answer="hello"), _tr("goodbye"))
    assert not res.passed


# --- ContainsAll / ContainsAny -------------------------------------------------

def test_contains_all_partial_credit():
    g = ContainsAll()
    res = g.grade(_t(must_contain=["foo", "bar", "baz"]), _tr("foo and bar"))
    assert not res.passed
    assert res.score == 2 / 3


def test_contains_any_passes_on_one():
    g = ContainsAny()
    res = g.grade(_t(any_of=["red", "green", "blue"]), _tr("the sky is blue"))
    assert res.passed


# --- JsonMatch -----------------------------------------------------------------

def test_json_match_subset_passes():
    g = JsonMatch()
    res = g.grade(_t(json={"name": "Alice"}), _tr('{"name": "Alice", "age": 30}'))
    assert res.passed


def test_json_match_strict_requires_equality():
    g = JsonMatch(strict=True)
    res = g.grade(_t(json={"name": "Alice"}), _tr('{"name": "Alice", "age": 30}'))
    assert not res.passed


def test_json_match_invalid_json_fails():
    g = JsonMatch()
    res = g.grade(_t(json={"x": 1}), _tr("not json"))
    assert not res.passed and "not valid JSON" in res.rationale


def test_json_match_nested():
    g = JsonMatch()
    res = g.grade(
        _t(json={"user": {"id": 7}}),
        _tr('{"user": {"id": 7, "name": "Z"}, "extra": true}'),
    )
    assert res.passed


# --- ToolCallCheck -------------------------------------------------------------

def test_tool_call_check_required_present():
    g = ToolCallCheck(required=["search"])
    res = g.grade(_t(), _tr(tool_calls=[{"name": "search", "input": {}, "result": "ok"}]))
    assert res.passed


def test_tool_call_check_forbidden_called():
    g = ToolCallCheck(forbidden=["delete_user"])
    res = g.grade(_t(), _tr(tool_calls=[{"name": "delete_user", "input": {}, "result": ""}]))
    assert not res.passed


def test_tool_call_sequence_partial_match():
    g = ToolCallSequenceCheck(["a", "b", "c"])
    tr = _tr(tool_calls=[
        {"name": "a", "input": {}, "result": ""},
        {"name": "x", "input": {}, "result": ""},
        {"name": "b", "input": {}, "result": ""},
    ])
    res = g.grade(_t(), tr)
    assert not res.passed
    assert res.score == 2 / 3


# --- OutcomeCheck --------------------------------------------------------------

def test_outcome_check_callable():
    g = OutcomeCheck(lambda task, tr: (tr.final_output == "done", "checked"))
    assert g.grade(_t(), _tr("done")).passed
    assert not g.grade(_t(), _tr("not done")).passed


def test_outcome_check_swallows_exceptions():
    def raises(*_):
        raise RuntimeError("boom")

    g = OutcomeCheck(raises)
    res = g.grade(_t(), _tr())
    assert not res.passed
    assert "boom" in res.rationale


# --- Composite -----------------------------------------------------------------

def test_composite_all_requires_every_pass():
    g = Composite([ExactMatch(), ContainsAll()], mode="all")
    res = g.grade(_t(answer="yes", must_contain=["yes"]), _tr("yes"))
    assert res.passed


def test_composite_any_passes_if_one_does():
    g = Composite([ExactMatch(), RegexMatch(r"^maybe")], mode="any")
    res = g.grade(_t(answer="no"), _tr("maybe"))
    assert res.passed


def test_weighted_grader_score_calc():
    g = WeightedGrader([(ExactMatch(), 0.3), (FuzzyMatch(threshold=0.5), 0.7)], threshold=0.4)
    # Exact fails (0.0). Fuzzy("hello" vs "hello world") ≈ 0.62.
    # Weighted = 0*0.3 + 0.62*0.7 ≈ 0.43 → above 0.4 threshold.
    res = g.grade(_t(answer="hello"), _tr("hello world"))
    assert res.passed
    assert 0.4 < res.score < 0.5


def test_weighted_grader_below_threshold():
    g = WeightedGrader([(ExactMatch(), 1.0)], threshold=0.5)
    res = g.grade(_t(answer="yes"), _tr("no"))
    assert not res.passed
