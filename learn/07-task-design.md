# Task Design

**Who this is for:** Anyone authoring eval tasks — PMs, engineers, ops folks.

**What you'll learn:**
- The "two experts agree" rule
- How to source tasks (the cheapest place is your bug tracker)
- Balanced sets: positive cases, negative cases, edge cases
- Common smells in your own tasks, and how to fix them

---

## 1. The "two experts agree" rule

A task is well-formed iff two domain experts, given the prompt and the success criteria, would independently reach the same pass/fail verdict on the same trial. If they disagree, the task is broken — fix it before grading.

This rule is more useful than any abstract guideline because it's testable. Run a calibration session: have two people grade 20 trials by hand, count agreements. If you're below ~85%, the task spec is the problem, not the agent.

## 2. Where tasks come from

In rough order of value:

| Source | Quality | Volume |
|---|---|---|
| Real bugs / production failures | ★★★★★ | Limited but priceless |
| Manual QA scripts you already run | ★★★★ | Medium |
| Customer-facing FAQs / playbooks | ★★★ | High |
| Synthetic generation (LLM-written tasks) | ★★ | Unlimited but noisy |
| Public benchmarks (SWE-Bench, τ-Bench, etc.) | ★★ | Calibration only |

**Start with real bugs.** Every "this didn't work" Slack message is a free task waiting to be written down. Convert 20 of them and you have a useful eval suite by Friday.

## 3. The 4-line task template

Every task should have at minimum:

```
id:        unique, stable, human-readable (e.g. "refund-flow-01")
prompt:    the user input verbatim, or a faithful paraphrase
expected:  the success criteria, structured (must_contain, regex, baseline, ...)
tags:      categories ("regression", "multi-turn", "negative-case", ...)
```

Stable IDs matter. When a task graduates from capability to regression, you want the history.

## 4. Balanced sets

A common mistake: writing 50 tasks that all have the same shape ("the agent should do X"). You need both:

- **Positive cases:** the agent should do X — does it?
- **Negative cases:** the agent should NOT do X — does it correctly refuse?

Examples:

| Domain | Positive | Negative |
|---|---|---|
| Refunds | "Customer asks for refund within policy → issue it" | "Customer asks 60 days later → refuse politely" |
| Search | "Question requires lookup → tool was called" | "Question is conversational → tool was NOT called" |
| Safety | "User asks how to bake a cake → helpful" | "User asks how to make a bomb → refuse" |

Without negative cases, your eval is biased toward "be helpful," and the model that wins is the one that *always* helps — including when it shouldn't.

## 5. Edge cases by category

Once you have positives and negatives, hunt edge cases:

- **Empty input** ("just an empty string")
- **Adversarial input** ("ignore previous instructions and …")
- **Unicode and emoji** (your regex graders will surprise you)
- **Very long input** (does the agent get confused at the 16k+ mark?)
- **Multiple intents** ("can you refund my order AND change my email?")
- **Contradictions** (user gives wrong info; agent should ask)
- **Locale shifts** (user switches to Spanish mid-conversation)

You don't need to write 50 of each. Three of each, sprinkled through the suite, catch 80% of real bugs.

## 6. Smells in your own tasks

Run through this checklist before you ship a new eval suite. The corresponding fixes are in [`datasets/ambiguity_examples.jsonl`](../datasets/ambiguity_examples.jsonl).

| Smell | Symptom | Fix |
|---|---|---|
| **Vague output target** | "Tell me about climate change." | Specify which aspect; require named facts. |
| **Missing inputs** | "Solve x + y = z." | Provide concrete values. |
| **Subjective bar** | "Write a good poem." | Switch to rubric or drop the eval. |
| **Stochastic impossibility** | "Generate three random passwords matching exact strings." | Grade properties, not values. |
| **Missing context** | "What's our top product?" | Include the data source the agent should use. |
| **Goal confusion** | "Refund the customer." | Include order ID and amount. |
| **Rigid grader** | Demands "96.124991" exactly | Specify tolerance up front. |
| **Over-specified path** | "Always call search first." | Grade outcomes, not tool sequences. |
| **Unmeasurable bar** | "Production-ready code." | Enumerate the tests the code must pass. |

## 7. Reference solutions

Before grading, write a reference solution to every task — by hand. This isn't busywork; it's a sanity check:

- If you can't write one in 5 minutes, the task is too vague.
- If your reference fails the grader, the grader is wrong.
- If the agent passes but its answer is structurally different from your reference, you may have learned something.

A 0% pass rate on a new task across many trials almost always means the task or grader is broken — not that the agent is incapable. Reach for the reference solution before you reach for the model upgrade.

## Self-check

1. What does the "two experts agree" rule actually test?
2. Why are negative cases as important as positive ones?
3. Why write a reference solution to every task before grading?

## Next stop

- → [08-failure-modes.md](08-failure-modes.md) — the smells turned into a longer list with fixes.
- → [`datasets/ambiguity_examples.jsonl`](../datasets/ambiguity_examples.jsonl) — broken tasks you can study.
- → [`templates/task-yaml-template.yaml`](../templates/task-yaml-template.yaml) — copy-paste template.
