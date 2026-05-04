# For Startup Founders

**Who this is for:** Founders, CEOs, and non-technical leaders making strategic decisions about AI products: where to invest, who to hire, what to build vs. buy, how to manage model risk.

**What you'll learn:**
- Why evals are the cheapest insurance you can buy in an AI startup
- How evals make you faster, not slower
- The "model agility" advantage — why eval-driven teams switch models in days, not quarters
- How to interview engineers about evals
- Build vs. buy decision framework

---

## 1. The strategic case in one paragraph

If you're shipping AI agents to customers, you have one durable advantage: **the speed at which you can adopt a better model**. New models drop every quarter. The companies that ship the upgrade in a week beat the ones that take three months to even know if it's safe. The thing that lets you ship in a week is a trustworthy eval suite. That's it. Without it, every model upgrade is a flying-blind launch — with it, you have a measured "is this better, by how much, and on which dimensions" answer the same afternoon.

## 2. Three financial reasons to start now

### Cheaper than support
A typical Series A AI product gets ~30% of inbound tickets from quality regressions the team didn't catch. A $40k investment in a serious eval suite typically eliminates 60-80% of those tickets. Math obvious.

### Cheaper than legal
The "AI did a bad thing" risk is real and asymmetric. An eval suite is your *prima facie* evidence of due care. Lawyers like documents that say "we tested for X with Y rigor and found N issues, fixed M, accepted the rest with Z mitigation."

### Cheaper than rehiring
Engineers leave. The folklore knowledge of "we tried that and it didn't work" walks out with them — unless it's a regression eval. Every fix should land with a test. This is *the* most valuable institutional memory you'll ever build.

## 3. The model-agility advantage

Imagine two companies in March 2026:

- **Company A** has a 200-task eval suite, run automatically on every push.
- **Company B** has manual QA and a "smoke test" Notion doc.

Anthropic releases Sonnet 4.7. Both companies want to upgrade.

- A swaps the model in one config line, runs the suite, gets a 12-page diff: 34 wins, 2 regressions on edge cases. They ship the upgrade in 4 days with the regressions documented and prioritized.
- B QAs by hand for two weeks, ships, then spends another two weeks firefighting customer reports about the regressions they didn't catch.

A's compute bill is the same. A's revenue is higher because they got the new capabilities sooner. A's customer trust is higher because nothing visibly broke. **The eval suite, by itself, is a structural margin advantage.**

## 4. How to interview engineers about evals

Don't ask "do you do evals?" — everyone says yes. Ask:

1. **"Show me a recent transcript of a failing eval."**
   The right answer: they pull one up immediately, show you what failed, walk you through the grader logic, and tell you whether it was a real regression or a grader bug. The wrong answer: they show you a dashboard with a percentage and no detail.

2. **"What's a thing you used to grade that you stopped grading?"**
   The right answer: a story about a brittle grader that punished correct behavior, and how they fixed it. The wrong answer: "we grade everything we set out to grade." (Nobody does.)

3. **"How do you know your LLM judge agrees with humans?"**
   The right answer: they've measured Cohen's kappa or some similar inter-annotator metric on a calibration set. The wrong answer: "we trust the model."

4. **"What's the most expensive eval you've decided not to run?"**
   The right answer: a tradeoff with reasoning. The wrong answer: "we run everything."

The senior engineer in your candidate pool can answer all four in 5 minutes. The mid-level engineer who claims senior can only answer the first one.

## 5. Build vs. buy

| Option | Use it when |
|---|---|
| **Build in-house** (this toolkit pattern, ~1 week) | You have specific domain rubrics, want full control, ship infrequently |
| **Use an eval framework** (Braintrust, LangSmith, Phoenix) | You want UI for non-engineers, dataset versioning, traces in one place |
| **Buy domain-specific evals** (HuggingFace, vendor benchmarks) | You're early, want to know "are we even in the right ballpark" |

The honest take: most teams over-buy. The Anthropic article says it: "frameworks are only as good as the eval tasks you run through them." A great task set in a janky harness beats a perfect dashboard with thoughtless tasks every time.

Recommendation: **build a small in-house harness first** (this repo does it in <500 LOC). After ~3 months you'll know what the team's real workflow is. Adopt a framework only when the team has earned the right to upgrade.

## 6. Five-minute board update on AI quality

If you have to brief a board on AI quality and you have one slide:

```
AI quality, this quarter:
- Regression suite: 187 tasks, 98% pass rate (last quarter: 96%).
- New capabilities shipped: 5 (escalation handling, multi-doc summarization, …).
- Capability eval pass rates climbed from 40% → 72% on hardest set.
- Production incidents traceable to model behavior: 1 (down from 4).
- Time to evaluate new Anthropic / OpenAI release: 2 days.
```

That's a board-quality slide. Without evals, you can't write it.

## Self-check

1. Why is "speed of model adoption" a structural advantage, and how do evals create it?
2. What's the single best question to ask in an eng interview about evals?
3. When does it make sense to build the eval harness in-house vs. adopt a framework?

## Next stop

- Want a comparison of the major frameworks? → [09-frameworks-comparison.md](09-frameworks-comparison.md)
- Need to brief your PMs? Send them → [02-for-product-managers.md](02-for-product-managers.md)
- Want to read the article that inspired this repo? → [Anthropic: Demystifying Evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
