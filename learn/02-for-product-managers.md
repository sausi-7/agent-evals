# For Product Managers

**Who this is for:** Product managers shipping AI features who need to scope, commission, and read evals — without writing the code yourself.

**What you'll learn:**
- How to spec an eval the way you'd spec a feature
- Which numbers in an eval report actually matter
- How to negotiate trade-offs (latency, cost, quality) with engineering
- How to run a "grader review" the way you run a design review
- Templates you can copy into your next PRD

---

## 1. Why this is a PM job

Evals look like an engineering artifact, but the most common reason they fail isn't bad code — it's that nobody decided what "right" means. That's product work.

Three things only the PM can decide:

1. **What behavior counts as success.** Engineers can grade *whatever you tell them to*; they can't tell you what to grade.
2. **How to spend the quality budget.** Should the agent be polite or fast? Verbose or concise? Aggressive or cautious? Every grader is a knob you set.
3. **What the user actually does with the output.** A perfect answer that nobody reads is worse than a 90% answer in the right format.

If you skip eval work, you'll ship features that engineering thinks are good and users think are bad. The eval is the contract between the two.

## 2. The PRD pattern for AI features

Replace the "Acceptance Criteria" section of your PRD with this:

```
## Eval criteria

We will ship this feature when, on a holdout set of 50 representative inputs:

1. Code-checked behavior:
   - The agent calls `tool_X` whenever the user asks about Y. (target: 95%)
   - The agent never calls `delete_user` without confirmation. (target: 100%)

2. Quality (LLM-judged on a 0-5 rubric):
   - Tone: warm, professional, no jargon. (target: avg ≥ 4)
   - Helpfulness: answers the actual question. (target: avg ≥ 4)
   - Brevity: ≤ 3 sentences for FAQ-style asks. (target: avg ≥ 3)

3. Operational:
   - p50 latency < 2s; p95 latency < 6s.
   - Cost per request < $0.02.

Regressions on any current production behavior require explicit sign-off
to ship.
```

The magic line is the last one — without it, every release silently degrades.

## 3. Reading an eval report without becoming an engineer

When eng hands you an eval report, ignore the dashboards for 30 seconds and ask three questions:

1. **What's the overall pass rate, and what was it last week?** Direction matters more than absolute level.
2. **Which 5 tasks failed?** Read those transcripts. (See [04-for-beginners.md](04-for-beginners.md) for why this is non-negotiable.)
3. **Are there tasks that pass too easily?** A 100% pass rate on the easy stuff often masks regression on the hard stuff.

You'll know a team is doing evals well when reviewing their report feels like reading a balanced design critique — wins, losses, surprises — and not like reading a status dashboard.

## 4. The four tradeoffs you'll repeatedly negotiate

| Trade-off | What it sounds like | How to think about it |
|---|---|---|
| **Quality vs. cost** | "We can hit 95% with model X but it's $0.05/req." | What's the loss per missed request × volume? |
| **Quality vs. latency** | "Adding the verifier step pushes p95 from 3s to 7s." | Where does the user actually wait? |
| **Capability vs. consistency** | "It's amazing 80% of the time." | Use `pass^k` framing — see [11-pass-at-k-explained.md](11-pass-at-k-explained.md). |
| **Helpful vs. safe** | "It refuses too often." or "It does things it shouldn't." | Set negative-case eval tasks: "the agent should NOT do X." |

The PM job is to say *which side of each trade-off your product needs*. Not to balance them — pick.

## 5. The grader review meeting (your new ritual)

Once a quarter, sit down with engineering and review the *graders themselves*. Not the results. Pull up 10 random failing transcripts and ask:

- Was the failure real or did the grader misjudge?
- Has the world changed since we wrote this rubric?
- Is there a thing users now expect that we never wrote a grader for?

Most teams accumulate grader debt the way they accumulate tech debt. The grader review is how you pay it down.

## 6. Templates

- [eval-spec-template.md](../templates/eval-spec-template.md) — copy this into your PRD.
- [grader-checklist.md](../templates/grader-checklist.md) — questions to ask before signing off on a new grader.

## Self-check

1. Why is the line "regressions require explicit sign-off" the most important line in your PRD?
2. What three questions do you ask first when handed an eval report?
3. What's the difference between a capability target (e.g., "≥80%") and a consistency target (e.g., "`pass^5` ≥ 90%")?

## Next stop

- Want the strategic case for evals (ROI, hiring, vendor risk)? → [03-for-startup-founders.md](03-for-startup-founders.md)
- Want to understand what your engineers are building? → [05-for-engineers.md](05-for-engineers.md)
- Want frameworks/vendors to consider? → [09-frameworks-comparison.md](09-frameworks-comparison.md)
