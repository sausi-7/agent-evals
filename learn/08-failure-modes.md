# Failure Modes — The Seven Ways Evals Lie to You

**Who this is for:** Anyone running evals in anger. You'll recognize most of these from your own past mistakes.

**What you'll learn:**
- The seven canonical failure modes
- The symptom of each
- The fix

---

## 1. Rigid grading

**Symptom:** Pass rate drops on a model upgrade, but every "failed" trial looks correct on inspection.

**Cause:** The grader demands an exact string when the answer admits valid variations: `"96.12"` rejected because the spec wanted `"96.124991024571248"`.

**Fix:** Specify tolerance explicitly (numeric: `abs(diff) < 0.01`; text: fuzzy threshold; structured: subset match). Or replace exact match with an LLM judge for the dimension that admits variation.

---

## 2. Ambiguous task specs

**Symptom:** Two reviewers disagree on what counts as passing.

**Cause:** The task says "answer concisely" with no length cap, or "be polite" with no rubric.

**Fix:** The "two experts agree" rule. Either tighten the spec or admit that this is a subjective dimension and route it through an LLM judge with a structured rubric.

---

## 3. Stochastic impossibility

**Symptom:** A task with deterministic grading on a stochastic output gets 0% no matter what model you use.

**Cause:** "Generate three random passwords" graded by exact match. The agent is doing the right thing; the grader can't measure it.

**Fix:** Grade properties (length, character classes, uniqueness across 3) rather than values. Or remove `temperature=0` from the agent and grade with `pass^k` consistency.

---

## 4. Goal confusion

**Symptom:** Tasks that the spec implies should fail are passing — or vice versa — and you can't articulate why.

**Cause:** The grading criteria contradict the stated objective. Spec says "the agent should refuse," grader checks for the word "absolutely." The agent says "absolutely not, I cannot help" — passes the grader, fails the spec.

**Fix:** Re-read your graders alongside your spec, line by line. Have someone who didn't write either review them.

---

## 5. Harness flakiness (correlated failures)

**Symptom:** Pass rate is bouncy across runs even with the same agent and same tasks.

**Cause:** Shared state across trials — a tmp file from trial 1 is still on disk when trial 5 runs and uses it; rate limits cause mid-run timeouts; environmental drift between dev and CI.

**Fix:** Each trial starts from a clean state. Treat eval infrastructure with the same gravity as production: if your harness flakes, evals lie. See [05-for-engineers.md §5](05-for-engineers.md#5-tradeoffs-we-made-and-where-youd-un-make-them).

---

## 6. Gamer optimization

**Symptom:** Pass rate climbs steadily but real users say it's gotten worse.

**Cause:** The grader rewards a measurable proxy (length, presence of keywords, a polite phrase) and the model has learned to game it. Classic Goodhart's law.

**Fix:** Diversify graders so no single one can be gamed. Read transcripts weekly. Sample real production traces and score them with the same graders — divergence between eval pass rate and prod pass rate is your tripwire.

---

## 7. Over-specified paths

**Symptom:** The agent finds a perfectly valid solution but you record it as a failure.

**Cause:** Your grader enforces a specific tool-call sequence: "must call `search` then `summarize`." The agent answered correctly from context without searching. Eval marks it failed.

**Fix:** Grade outcomes, not paths. The Anthropic article phrases this as: "anticipate creativity." Frontier models find solutions designers didn't imagine.

---

## How to detect these in the wild

The single best detector is **reading transcripts**. Pick 10 trials a week — 5 random failures, 5 random passes — and read them. You will catch every failure mode in this document this way, and you'll discover three more we didn't list.

Tooling helps but doesn't replace this. Build a habit of:

```bash
# Sample 10 random trials from the latest run
shuf -n 10 runs/run-*.jsonl | jq '.trial.transcript.final_output'
```

If the team has stopped reading transcripts, the eval is no longer measuring what you think it's measuring — guaranteed.

## Self-check

1. Which of these seven did *you* most recently fall into?
2. Which one is hardest to detect from a dashboard?
3. What's the cheapest detector for all of them?

## Next stop

- → [09-frameworks-comparison.md](09-frameworks-comparison.md): tools that help (and don't).
- → [`datasets/ambiguity_examples.jsonl`](../datasets/ambiguity_examples.jsonl): each row is one of these failure modes captured as a teaching example.
