# Grader Cookbook

Twelve grader recipes you can copy and adapt. Each one names the family it belongs to, the failure mode it's designed to catch, and points at a runnable example.

---

### 1. `ExactMatch` — "must answer exactly this"

**Family:** code-based string match.
**Catches:** wrong answer, formatting drift.
**Use it when:** the task has one canonical answer.

```python
from agent_evals.graders import ExactMatch
grader = ExactMatch(expected_field="answer")  # reads task.expected["answer"]
```

Pitfall: case sensitivity bites. The default is case-insensitive — switch with `case_sensitive=True` only when you mean it.

---

### 2. `RegexMatch` — "must match this pattern"

**Family:** code-based string match.
**Catches:** structural failures (no number where one was expected, missing tag).

```python
from agent_evals.graders import RegexMatch
grader = RegexMatch(r"\$\d+(\.\d{2})?")  # any USD amount
```

Per-task patterns: pass `expected_field="pattern"` and put the pattern in `task.expected["pattern"]`.

---

### 3. `FuzzyMatch` — "must be ≥ X% similar"

**Family:** code-based string match.
**Catches:** paraphrase drift while keeping a single hard threshold.

```python
from agent_evals.graders import FuzzyMatch
grader = FuzzyMatch(threshold=0.85)
```

Use when an LLM judge would be overkill and exact match is too strict.

---

### 4. `ContainsAll` / `ContainsAny` — "must mention these / one of these"

**Family:** code-based string match.
**Catches:** missing required facts, missing acknowledgements, missing CTAs.

```python
from agent_evals.graders import ContainsAll, ContainsAny
must_mention = ContainsAll()  # task.expected["must_contain"] = ["refund", "30 days"]
acknowledged = ContainsAny()  # task.expected["any_of"] = ["sorry", "apologize"]
```

`ContainsAll` returns partial credit (fraction present), which is perfect for capability evals.

---

### 5. `JsonMatch` — "must produce valid JSON containing these keys/values"

**Family:** code-based structured output.
**Catches:** invalid JSON, missing fields, wrong types.

```python
from agent_evals.graders import JsonMatch
strict = JsonMatch(strict=True)        # exact equality
subset = JsonMatch()                   # every expected key/value present
```

Subset mode is more useful in practice — the agent often returns extra fields you didn't ask for, but that's OK.

---

### 6. `LLMJudge` — "score against this rubric"

**Family:** model-based.
**Catches:** open-ended quality (tone, helpfulness, structure).

```python
from agent_evals.graders import LLMJudge

rubric = """Score 0-5 on:
1. helpfulness — answers the actual question
2. tone — warm and professional
3. brevity — no padding
"""

grader = LLMJudge(rubric=rubric, pass_threshold=4)
```

The rubric is automatically prompt-cached, so cost stays low across many calls. Calibrate against humans before you trust it ([example 10](../examples/10_calibrating_judge_to_human.py)).

---

### 7. `PairwiseJudge` — "is A or B better?"

**Family:** model-based.
**Catches:** quality regressions vs. a known-good baseline.

```python
from agent_evals.graders import PairwiseJudge
grader = PairwiseJudge(rubric="judge by clarity and accuracy")
# task.expected["baseline"] = the prior model's response to compare against
```

Pairwise judging is often more reliable than absolute rubric scoring — humans (and LLMs) are better at comparison than calibration.

---

### 8. `ToolCallCheck` — "did it use (or not use) this tool?"

**Family:** transcript inspection.
**Catches:** the agent answering from training data when it should have searched; calling dangerous tools without confirmation.

```python
from agent_evals.graders import ToolCallCheck
grader = ToolCallCheck(required=["search"], forbidden=["delete_user"])
```

Watch out: don't enforce a *sequence* of tool calls unless the order is genuinely required.

---

### 9. `OutcomeCheck` — "did the world end up right?"

**Family:** state verification.
**Catches:** the agent claiming it did something it didn't actually do.

```python
from agent_evals.graders.outcome import OutcomeCheck

def refund_was_issued(task, transcript):
    row = db.execute("SELECT * FROM refunds WHERE order_id = ?", (task.expected["order_id"],)).fetchone()
    return (row is not None, f"refund row: {row}")

grader = OutcomeCheck(refund_was_issued, name="refund_in_db")
```

This is the pattern Anthropic emphasizes: outcomes ≠ what the agent claims in the transcript. Always grade the world.

---

### 10. `Composite` — "all of these / any of these / majority"

**Family:** combinator.
**Catches:** the gap between "passed one check" and "actually passed."

```python
from agent_evals.graders import Composite, ContainsAll, ToolCallCheck, LLMJudge
grader = Composite([
    ContainsAll(),
    ToolCallCheck(required=["search"]),
    LLMJudge(rubric=tone_rubric, pass_threshold=4),
], mode="all", name="full_check")
```

Most production evals are composites. Build them up; don't try to write one mega-grader.

---

### 11. `WeightedGrader` — "this matters more than that"

**Family:** combinator.
**Catches:** the false binary of "this trial passed" — useful when you want a continuous "quality" signal.

```python
from agent_evals.graders import WeightedGrader, ContainsAll, LLMJudge
grader = WeightedGrader([
    (ContainsAll(), 0.3),                     # facts matter
    (LLMJudge(rubric=tone_rubric), 0.7),      # but tone matters more
], threshold=0.7)
```

Use this when you're in the "improving capability" phase and want to track gradient, not just a binary pass.

---

### 12. The "secret weapon" — a custom grader in 10 lines

You don't need to use the supplied graders. Anything implementing the protocol works:

```python
from agent_evals.graders.base import BaseGrader, GradeResult

class WordCountUnder(BaseGrader):
    name = "word_count_under"

    def __init__(self, max_words: int):
        super().__init__()
        self.max_words = max_words

    def grade(self, task, transcript):
        n = len(transcript.final_output.split())
        passed = n <= self.max_words
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=1.0 if passed else max(0.0, 1 - (n - self.max_words) / self.max_words),
            rationale=f"{n} words (max {self.max_words})",
        )
```

When you find yourself reaching for an LLM judge for something that's actually deterministic, write a 10-line grader instead. Cheaper, faster, more debuggable.

---

## Self-check

1. When would you reach for `LLMJudge` over `ContainsAll`?
2. Why is enforcing a tool-call *sequence* often a smell?
3. What does an `OutcomeCheck` catch that no other grader can?

## Next stop

- → [07-task-design.md](07-task-design.md): writing the tasks these graders run against.
- → [08-failure-modes.md](08-failure-modes.md): the bugs your graders will silently develop.
