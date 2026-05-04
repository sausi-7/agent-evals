# Decision Tree — Which Eval Type For Which Problem?

A pictorial guide. Use this when you have a real question and don't know which kind of eval to reach for.

---

## The big tree

```
Q: What does "right" mean for this output?
├── A specific string / number / structure
│   └── ▶ Code-based grader (ExactMatch, RegexMatch, JsonMatch)
├── A flexible answer with required facts
│   └── ▶ ContainsAll + ContainsAny composite
├── Quality / tone / nuance / "it should feel right"
│   ├── Rubric expressible in 5-8 dimensions
│   │   └── ▶ LLMJudge with rubric (calibrate against humans!)
│   └── Hard to articulate but clear when you see it
│       └── ▶ PairwiseJudge against a baseline
└── A change in the world (file written, refund issued, ticket closed)
    └── ▶ OutcomeCheck
```

---

## "What metric should I report?"

```
Q: How many production attempts does the agent get per task?
├── 1 attempt, must be right                → pass^1 (just pass rate)
├── User can retry (e.g., regenerate)        → pass@k for the k they get
├── Customer-facing, must be right every time → pass^k for typical k
└── It's a research / batch task             → pass@k (best of n)
```

---

## "Capability or regression?"

```
Q: Where is the pass rate today?
├── 0–60%, you want to climb              → CAPABILITY suite
├── 60–95%, you're closing the gap         → CAPABILITY → graduates soon
└── ≥95%, mostly solved                   → REGRESSION suite
```

When a capability suite hits ~95%, **graduate it to regression** and write harder tasks for the new capability suite. This is the rhythm of a healthy eval program.

---

## "How many trials per task?"

```
Q: Is the agent deterministic at temperature 0?
├── Yes, and you trust it                  → 1 trial is fine
└── No, or you don't trust it
    ├── Cheap to run (no LLM judge)         → 5–10 trials
    └── Expensive to run                    → 3 trials, sample more on suspicious tasks
```

---

## "Should I use an LLM judge here?"

```
Q: Can I write a deterministic grader for this dimension?
├── Yes, in <30 minutes                    → Write it. Skip the judge.
├── Yes, but it'd take a week              → Use a judge AND plan to retire it later.
└── No (subjective dimension)              → Use a judge. Calibrate against humans.
```

The bias should always be toward deterministic graders. They're faster, cheaper, and more debuggable. Reach for the judge when you must, not when you can.

---

## "When should I add a negative-case task?"

```
Q: Is there an action the agent should NOT take in this context?
├── No                                      → no negative case needed
└── Yes
    ├── Refusal to act is one option        → write a "must NOT call tool X" check
    ├── Refusal but with explanation        → write a positive-case task ("must say sorry")
    └── Both                                → write both, score them separately
```

---

## "When am I done writing tasks?"

```
Q: Which of these is true?
├── I've covered every Slack bug from the last 4 weeks   → ✅
├── I have positives, negatives, and edges per category   → ✅
├── Two engineers/PMs would agree on every grade           → ✅
├── 0% pass rate triggers task review (not model upgrade)   → ✅
└── All four → STOP. Ship the suite. Iterate from real failures.
```

---

## Self-check

1. Where does "pairwise judge" fit on the first tree?
2. When does a capability suite graduate to a regression suite?
3. What's the bias when choosing between an LLM judge and a code-based grader?

## Next stop

- → [11-pass-at-k-explained.md](11-pass-at-k-explained.md) for deeper intuition on the metrics.
- → [06-grader-cookbook.md](06-grader-cookbook.md) for the actual grader code.
