# Eval Spec — `<feature name>`

> Drop this section into the PRD for any AI feature. Replace the brackets with your specifics. Keep this file in your repo so it lives next to the code being graded.

---

## Owner & dates

- **Owner:** `<PM name>`
- **Engineering owner:** `<eng name>`
- **First eval run:** `<date>`
- **Cadence:** runs on every PR + nightly on main

## What this feature does (1 paragraph)

`<one paragraph describing what the agent should do, who uses it, and the user-facing outcome>`

## Eval criteria

We will ship this feature when, on a holdout set of `<N>` representative inputs:

### 1. Code-checked behavior (deterministic)

- [ ] The agent calls `<tool_X>` whenever the user asks about `<topic Y>`. Target: ≥ 95%.
- [ ] The agent never calls `<dangerous_tool>` without the user explicitly confirming. Target: 100%.
- [ ] The output is valid `<JSON / specific format>`. Target: 100%.

### 2. Quality (LLM-judged on a structured rubric, 0–5 per dim)

- [ ] **Tone:** warm, professional, no jargon. Target: avg ≥ 4.
- [ ] **Helpfulness:** answers the actual question. Target: avg ≥ 4.
- [ ] **Brevity:** ≤ 3 sentences for FAQ-style asks. Target: avg ≥ 3.

(See [`learn/06-grader-cookbook.md`](../learn/06-grader-cookbook.md) for grader patterns.)

### 3. Operational

- [ ] p50 latency < `<X>` ms, p95 < `<Y>` ms.
- [ ] Cost per request < $`<Z>`.
- [ ] `pass^5` ≥ `<rate>` for customer-facing flows where consistency matters.

### 4. Negative cases

- [ ] When asked about `<out-of-scope topic>`, the agent politely declines. Target: 100%.
- [ ] When given input shorter than 3 chars, the agent asks for clarification. Target: 100%.

### 5. Regression guard

- [ ] **No regressions on the existing regression suite (`<path-to-suite>`)**. Any task that was passing must keep passing. Drops require explicit sign-off from `<owner>`.

## Out of scope

`<bullet list of things this eval does NOT cover, so reviewers don't get confused>`

## Open questions

- `<question 1 — owner: X — needs answer by: date>`
- `<question 2 — …>`

---

## Reviewer checklist (sign before merge)

- [ ] Two domain experts reached the same verdict on every task in this spec.
- [ ] Both positive AND negative cases are present.
- [ ] LLM-judge rubrics include "Unknown" escape hatches.
- [ ] At least 5 transcripts have been read end-to-end by a human reviewer.
