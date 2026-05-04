# Fundamentals: What an Agent Eval Actually Is

**Who this is for:** Anyone who wants the canonical mental model of agent evaluations in one sitting. This is the doc the other audience guides build on.

**What you'll learn:**
- What "eval" means precisely (and what it doesn't)
- The three building blocks: task, agent, grader
- Capability vs. regression — the two flavors that exist for different reasons
- Why non-determinism changes everything, and how `pass@k` and `pass^k` handle it
- Where evals fit alongside production monitoring and A/B tests

---

## 1. The one-sentence definition

**An evaluation is a piece of code that gives an AI agent a task, runs it, and grades the result against criteria you specified ahead of time.**

That's it. The rest of this document is detail.

If you've ever written a unit test, an eval is the same shape — input goes in, output comes out, an assertion checks it. The differences:

- The "function" is a probabilistic agent, so you usually run multiple **trials** per task.
- The output is often free-form text or a sequence of actions, so the assertion is sometimes another model call.
- The "test suite" is called an **eval suite**, and it lives next to your code with the same gravity as your unit tests.

## 2. The three building blocks

Every eval has exactly three pieces. Memorize these names — the entire toolkit is built around them.

### Task
A single test case with **inputs** and **success criteria**. Examples:
- *Task:* "Refund the customer's last order." → *Success:* the refund tool was called with the right order ID and the conversation closes politely.
- *Task:* "What was Q3 revenue per the attached 10-K?" → *Success:* the answer matches the value on page 47.

A collection of tasks is a **task set** or **eval suite**.

### Agent (the system under test)
The thing being evaluated. Could be a single model call, a chain, or a complex tool-using loop. The eval doesn't care about the internals — it cares about behavior.

### Grader
The logic that decides if a trial passed. Three families:

| Type | How it grades | When to use it |
|---|---|---|
| **Code-based** | String match, regex, structured-output equality, runs unit tests, inspects state | Output has a verifiable shape |
| **Model-based (LLM judge)** | Another model reads the transcript and scores against a rubric | Output is open-ended; "good" is subjective |
| **Human** | A person reads it and decides | Calibrating other graders, gold-standard sampling |

A single task can have multiple graders. (Was the right tool called? AND was the response polite? AND did it finish in fewer than 8 turns?)

## 3. Trials, transcripts, and outcomes

A **trial** is one attempt at a task. Because LLMs are non-deterministic, you typically run several trials per task and look at aggregate pass rate.

A **transcript** (also called *trace* or *trajectory*) is the full record of what happened during a trial: every tool call, every model output, every intermediate result. Read transcripts. This is the single highest-leverage habit in eval work — most "the agent failed" reports turn out, on transcript inspection, to be "the grader was wrong."

The **outcome** is the final state of the world after the trial — distinct from what the transcript shows. An agent might *claim* it filed the report, but the outcome grader checks whether the file actually exists.

## 4. Capability evals vs. regression evals

These are the same code structure but used for opposite purposes:

| | Capability eval | Regression eval |
|---|---|---|
| **Question it asks** | Can the agent do this hard thing yet? | Can it still do the things it used to? |
| **Target pass rate** | Low at first (10–60%) | Near-100% |
| **Reaction to failure** | Means there's a hill to climb — guides next sprint | Means something broke — block release |
| **Lifecycle** | Graduates into a regression eval once mostly solved | Stays forever |

A healthy team has both. Capability evals provide the "where to invest" signal. Regression evals provide the "don't ship broken" signal.

## 5. Non-determinism and the two `pass` metrics

Run the same task 10 times and you'll often see different results. Two metrics handle this:

- **pass@k** — the probability the agent gets it right *at least once* in `k` tries. Goes **up** as `k` grows. Right metric when one working answer is enough (e.g., "find a working solution to this puzzle").
- **pass^k** — the probability the agent gets it right *every single time* across `k` tries. Goes **down** as `k` grows. Right metric when consistency matters (e.g., a customer-facing agent that has to be polite 100% of the time).

A coin-flip intuition: if a coin lands heads 70% of the time, then `pass@2 = 91%` (heads at least once in two flips), but `pass^2 = 49%` (heads both times). Same coin, very different stories. See [11-pass-at-k-explained.md](11-pass-at-k-explained.md) for the deep dive.

## 6. Where evals fit alongside other quality methods

Evals are powerful but not sufficient. Real teams stack them with:

| Method | What it catches that evals miss |
|---|---|
| **Production monitoring** | Real-world distribution shift; novel user behaviors |
| **A/B tests** | Whether a change actually moves business metrics |
| **User feedback** | Subjective issues only humans notice |
| **Manual transcript review** | Subtle issues that show up in 1% of cases |
| **Human studies** | The ground truth that calibrates your LLM judges |

The golden ratio: **automated evals catch 80% of issues at 10% of the cost** of the alternatives. Use them as the first line of defense, fall back to the others for what they miss.

## 7. The shape of a healthy eval program

Borrowed from the Anthropic article and adapted with our own emphasis:

1. **Start early.** 20 hand-picked tasks beat 200 synthetic ones.
2. **Source from real failures.** Convert every bug report into a task.
3. **Write unambiguous tasks.** If two domain experts can't agree on pass/fail without discussion, the task is broken.
4. **Build balanced sets.** Include negative cases (where the agent should *not* do X).
5. **Run from clean state.** Shared state across trials = mysterious flakiness.
6. **Prefer deterministic graders.** Reach for an LLM judge only when you must.
7. **Read transcripts.** Always. Every week.
8. **Watch for saturation.** When pass rate hits 100%, the eval has stopped giving you signal — graduate it to regression and write harder ones.

## Self-check

Before moving on, make sure you can answer:

1. What's the difference between a transcript and an outcome?
2. When would you use `pass^k` instead of `pass@k`?
3. Why do graders that enforce a specific tool-call sequence tend to be brittle?

(Answers in [glossary.md](glossary.md) — search for the terms.)

## Next stop

- New to coding? → [04-for-beginners.md](04-for-beginners.md)
- Building this for your team? → [05-for-engineers.md](05-for-engineers.md)
- Want concrete grader code? → [06-grader-cookbook.md](06-grader-cookbook.md)
- Ready to run something? → [`examples/01_hello_eval.py`](../examples/01_hello_eval.py)
