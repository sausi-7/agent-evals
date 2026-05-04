# Grader Sign-off Checklist

Use this checklist before merging a new grader (or a grader change). It catches the failure modes from [`learn/08-failure-modes.md`](../learn/08-failure-modes.md) before they reach production.

## Before writing the grader

- [ ] I can describe the dimension this grader measures in one sentence.
- [ ] I know whether this grader belongs to a capability or regression suite.
- [ ] I know what the target pass rate is and why.

## Specification

- [ ] Two reviewers agreed on the verdict for 10 sample trials by hand. (If not, the spec is broken — fix it before coding.)
- [ ] Tolerance is explicit (numeric: ε; text: fuzzy threshold; structured: subset vs strict).
- [ ] The grader handles malformed agent output (empty string, truncation, non-JSON when JSON is expected).

## Implementation

- [ ] The grader is a single class with one `grade(task, transcript)` method.
- [ ] `rationale` answers "why did this trial fail" in <100 chars.
- [ ] No external state. The grader is pure given (task, transcript).
- [ ] If model-based, an "Unknown" escape hatch exists.
- [ ] Type-hinted; passes mypy/ruff if used.
- [ ] Has a unit test with at least one passing case and one failing case.

## Calibration (model-based graders only)

- [ ] At least 20 trials have been graded by both a human and this grader.
- [ ] Cohen's kappa between human and grader ≥ 0.6. (See [`examples/10_calibrating_judge_to_human.py`](../examples/10_calibrating_judge_to_human.py).)
- [ ] If kappa < 0.6, the rubric was iterated until it crossed 0.6 — or the grader was rejected.
- [ ] The rubric is wrapped in `cache_control` so repeated runs aren't expensive.

## Smell checks

- [ ] **Not over-specified:** the grader doesn't enforce a tool-call sequence unless the order is genuinely required.
- [ ] **Not gameable:** at least one human looked at the rubric and tried to think of a degenerate output that would pass it. None found.
- [ ] **Not stochastically impossible:** if the agent's answer can vary, the grader admits the variation.

## After merge

- [ ] First week: I will read 10 random trials graded by this thing and verify the verdicts make sense.
- [ ] First month: I will compare this grader's pass rates against ground-truth user feedback (NPS, CSAT, support tickets).

---

If any of these are unchecked, **do not merge**. The cost of a bad grader is silent — your suite reports green while production rots.
