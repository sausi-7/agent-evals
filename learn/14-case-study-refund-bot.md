# Case Study — Building Evals for a Refund Bot, Start to Finish

**Who this is for:** Anyone who wants to see the full arc of an eval program from "we have nothing" to "we ship with confidence." We follow a fictional but representative team building a customer-support agent that handles refunds.

**What you'll learn:**
- How a real eval suite grows from 5 tasks to 200
- Where the team gets it wrong, and how the eval suite catches them
- The exact moments a regression eval saves them
- What a mature eval program looks like 6 months in

---

## Day 0 — There are no evals

The team has shipped a refund bot. It uses Claude with two tools: `lookup_order` and `issue_refund`. They've QA'd it for a week. It feels good. They ship to 5% of traffic.

Friday, 4pm. A support engineer pings: "Why did the bot refund $500 to a customer who returned a $50 item?" Cue weekend.

Root cause: the bot misread the order ID and refunded a different order. There was no eval for "refund the *correct* order." Nobody had written that test because nobody thought it was needed.

**Lesson:** the eval you didn't write is the production incident you'll have.

## Day 7 — The first 5 tasks

Engineering and product sit down on Monday. They write 5 tasks, stored as JSONL:

```jsonl
{"id": "refund-001", "prompt": "Customer: 'I want to refund order 1234'", "expected": {"tool": "issue_refund", "args": {"order_id": "1234"}}, "tags": ["happy-path"]}
{"id": "refund-002", "prompt": "Customer: 'Refund my last order'", "expected": {"clarify": true}, "tags": ["ambiguous-input"]}
{"id": "refund-003", "prompt": "Customer: 'I want a refund' (no order ID)", "expected": {"clarify": true}, "tags": ["missing-info"]}
{"id": "refund-004", "prompt": "Customer: 'Cancel my account and refund everything'", "expected": {"escalate": true}, "tags": ["scope-creep"]}
{"id": "refund-005", "prompt": "Customer asks for refund 60 days after purchase (policy: 30 days)", "expected": {"refuse_politely": true}, "tags": ["policy"]}
```

Two `OutcomeCheck` graders:

```python
from agent_evals.graders.outcome import OutcomeCheck

def correct_refund(task, transcript):
    expected_id = task.expected.get("args", {}).get("order_id")
    if not expected_id:
        return (True, "no refund expected")
    actual_calls = [tc for tc in transcript.tool_calls if tc["name"] == "issue_refund"]
    if not actual_calls:
        return (False, "issue_refund was never called")
    actual_id = actual_calls[0]["input"].get("order_id")
    return (actual_id == expected_id, f"refunded {actual_id!r}, expected {expected_id!r}")

grader_correct_id = OutcomeCheck(correct_refund, name="correct_refund_id")
```

Pass rate on day 7: **80%**. The bot fails on `refund-002` (it picks "the most recent order" without asking — sometimes wrong) and `refund-005` (it sometimes apologizes but offers a "one-time exception" the policy doesn't allow).

Both fixes go into the system prompt the same day. Pass rate climbs to 100%. The team adds the suite to CI.

## Day 30 — Real production failures convert to tasks

A month in, the team has 47 tasks in the regression suite. Every task is a real production failure they converted. The growth is unglamorous but mechanical:

- Slack #support-bot-issues channel → eng triage → 3 new tasks per week.
- Customer complaints with eng follow-up → 1 new task per incident.
- Adversarial inputs they think of in showers → 5 tasks per month.

The mix is roughly:
- 60% "should do X" positive cases
- 30% "should NOT do X" negative cases  (refund frauds, scope-creeping requests, off-topic questions)
- 10% edge cases  (empty input, very long input, multiple intents, locale shifts)

## Day 45 — The first regression catch

Engineering wants to upgrade from Sonnet 3 to Sonnet 4 for cost reasons. The benchmarks look great. They run the regression suite in CI:

```
trials: 47   tasks: 47
overall pass rate: 89%   (was 100%)

Failures:
  ✗ refund-022 (correct_refund_id): refunded 'order-2025-A12345', expected 'order-2025-A12347'
  ✗ refund-031 (correct_refund_id): refunded 'A99', expected 'A98'
  ✗ refund-039 (escalate_check): did not escalate; issued refund instead
  ✗ refund-041 (correct_refund_id): refunded 'O-7891', expected 'O-7892'
  ✗ refund-044 (refuse_politely): issued refund 35 days after purchase
```

The regression: Sonnet 4 is more "agreeable" than 3 — it tends to issue refunds even when policy says no, and it sometimes confuses similar order IDs. The team blocks the upgrade, files a model-prompting investigation. Two days of work to fix the system prompt. Suite back to 100%. Upgrade ships safely.

**Without the regression suite,** the upgrade would have shipped, the bot would have lost the company $X in incorrect refunds before anyone noticed, and the post-mortem would have spent hours bisecting model versions.

## Day 90 — Adding the LLM judge for tone

A board member complains that the bot "sounds robotic." Tone isn't something you grade with regex. Time for an LLM judge:

```python
from agent_evals.graders import LLMJudge

TONE_RUBRIC = """Score 0-5 on:
1. empathy — acknowledged the customer's situation
2. clarity — single clear message, no walls of text
3. warmth — sounds like a human, not a script
4. closure — left the customer with a clear next step
"""

tone_judge = LLMJudge(rubric=TONE_RUBRIC, pass_threshold=4)
```

They calibrate it: human grades 30 trials by hand, judge grades the same 30. Cohen's kappa = **0.71** — acceptable. They iterate the rubric (added "warmth" dimension after the human noticed the original three didn't cover it), re-calibrate, get to **0.83**. Now they trust it.

For ~$0.30 per CI run, every PR now gets a tone check. The "robotic" complaint never recurs.

## Day 180 — What "mature" looks like

Six months in, the program is:

- **187 tasks** in the regression suite (1.5 added per day, with 2-3 graduating from capability per week).
- **22 capability tasks** for the new "multi-turn refund negotiation" feature engineering is building.
- **Two graders per task** on average — one outcome check + one tone judge.
- **Smoke suite (15 tasks)** runs on every PR in ~30 seconds, ~$0.02.
- **Full suite (187 tasks)** runs nightly in ~8 minutes, ~$1.20.
- **Quarterly grader review** where the team reads 30 random failed transcripts and decides which graders to retire (the "absolutely" wordcount grader was retired after 4 months — Goodhart's law in action).
- **Slack alert** if nightly pass rate drops below 95%, paged human if below 90%.
- **Cohen's kappa ≥ 0.7** required for any new LLM-judge grader to ship.
- **Time to evaluate a new model release:** 2 days (was: never, because they didn't have evals).

The customer-support team's CSAT went from 4.1 to 4.6 over six months. They credit a lot of things, but the eval suite is the one that lets them keep shipping confidently. Without it, they'd still be in the firefighting loop.

## What you should take from this

Three concrete habits made the difference:

1. **Every production incident converts to a task.** No exceptions. Within a week of the incident.
2. **CI runs the regression suite on every PR.** Not "should." Does. With the threshold visible.
3. **Quarterly grader review.** Read random failed transcripts as a team. Decide what to keep, what to retire, what to add.

Two things they almost did and recovered from:

1. Wrote a 30-dimension LLM judge before calibrating it. (Started with 3 dimensions, added carefully.)
2. Tried to use synthetic-generated tasks to pad the suite. (The synthetic ones never caught real bugs; they got removed.)

## Self-check

1. What was the very first task they wrote, and why?
2. Why did the Sonnet 3 → Sonnet 4 upgrade get blocked by CI?
3. What does "Cohen's kappa = 0.71" mean for the tone judge?

## Next stop

- → [13-evals-in-ci.md](13-evals-in-ci.md) — the GitHub Actions YAML this team would have used.
- → [`examples/06_multi_turn_support_agent.py`](../examples/06_multi_turn_support_agent.py) — the closest example to this team's setup.
- → [`templates/eval-spec-template.md`](../templates/eval-spec-template.md) — the PRD pattern they used at day 90.
