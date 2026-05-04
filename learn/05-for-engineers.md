# For Engineers

**Who this is for:** Engineers and ML practitioners building, running, or maintaining the eval system. Assumes you can read Python and have used the Anthropic SDK at least once.

**What you'll learn:**
- How this toolkit is laid out and why
- The grader contract — what makes a "good" grader
- How the harness handles non-determinism, parallelism, and persistence
- Wiring prompt caching into the LLM judge
- When to outgrow this toolkit (and what to migrate to)

---

## 1. Architecture in one diagram

```
                    ┌─────────────┐
                    │  TaskSet    │  JSONL of {id, prompt, expected, ...}
                    └──────┬──────┘
                           │ for each task × N trials
                           ▼
                    ┌─────────────┐         ┌────────────┐         ┌──────────────┐
                    │ EvalHarness │ ──────▶ │  Agent     │ ──────▶ │ LLMProvider  │
                    └──────┬──────┘         └────────────┘         │  Anthropic   │
                           │ Transcript                            │  OpenAI      │
                           ▼                                       │  Ollama      │
                    ┌─────────────┐         ┌────────────┐         └──────────────┘
                    │  Grader[s]  │ ──────▶ │ GradeResult│
                    └──────┬──────┘         └────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  RunResult  │ → JSONL run log + HTML report
                    └─────────────┘
```

Six files do the heavy lifting:

- [`tasks.py`](../toolkit/src/agent_evals/tasks.py) — pydantic models for `Task`, `Transcript`, `Trial`.
- [`graders/base.py`](../toolkit/src/agent_evals/graders/base.py) — the `Grader` protocol: `grade(task, transcript) -> GradeResult`.
- [`harness.py`](../toolkit/src/agent_evals/harness.py) — thread-pooled run loop with JSONL persistence.
- [`metrics.py`](../toolkit/src/agent_evals/metrics.py) — pass@k, pass^k, agreement.
- [`reports.py`](../toolkit/src/agent_evals/reports.py) — self-contained HTML.
- [`providers/`](../toolkit/src/agent_evals/providers/) — the LLM seam (Anthropic / OpenAI / Ollama).

Total LOC: ~1100. Read every line in an evening, modify it in another. The provider layer is what makes "swap models in CI" a one-line change. See [12-providers-and-keys.md](12-providers-and-keys.md) for the full guide.

## 2. The grader contract

A grader is a function `(Task, Transcript) -> GradeResult`. Real shape:

```python
class Grader(Protocol):
    name: str
    def grade(self, task: Task, transcript: Transcript) -> GradeResult: ...
```

Three properties of a good grader:

1. **Idempotent on identical inputs.** Code-based graders trivially are. LLM judges aren't — that's why we calibrate them ([example 10](../examples/10_calibrating_judge_to_human.py)).
2. **Honest about uncertainty.** Don't return "fail" when you mean "I can't tell." Add `unknown=true` to `details` and exclude those trials from your aggregates.
3. **Cheap to debug.** `rationale` should answer "why did this trial fail?" in under 100 characters. Verbose rationales are how teams stop reading transcripts.

The composite pattern is the meat: most real evals are 2-4 simple graders combined. See [`composite.py`](../toolkit/src/agent_evals/graders/composite.py).

## 3. Harness internals

```python
class EvalHarness:
    def run(self, tasks: Iterable[Task]) -> RunResult:
        plan = [(task, i) for task in tasks for i in range(self.trials_per_task)]
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            futures = {pool.submit(self._run_one, t, i): (t, i) for t, i in plan}
            for fut in as_completed(futures):
                result.graded_trials.append(fut.result())
                if run_path: append_jsonl(run_path, fut.result().model_dump())
        return result
```

Three things to know:

- **Threads, not asyncio.** Most agent code already does its own waiting; threads compose with everything (sync APIs, blocking subprocesses, retries) without coloring functions.
- **Append-only JSONL during the run.** If the process dies halfway, you keep partial results. JSONL is the persistence format for all eval outputs.
- **Agent crashes are recorded as failed trials.** A `Task` should never crash the harness — see `_run_one`'s exception handler.

If you outgrow threads (you have 1000+ concurrent trials, or you need rate-limit-aware backpressure), drop in `asyncio` + a semaphore. The change is ~30 lines.

## 4. Prompt caching the LLM judge

The rubric is the same on every grade call. The trial-specific transcript is small. That's the perfect cache shape:

```python
self.client.messages.create(
    model=self.model,
    system=[
        {"type": "text", "text": JUDGE_SYSTEM},                         # short, hot
        {"type": "text", "text": f"<rubric>\n{rubric}\n</rubric>",
         "cache_control": {"type": "ephemeral"}},                       # long, stable → cache
    ],
    messages=[{"role": "user", "content": user_msg}],                   # task-specific
)
```

Anthropic's prompt cache has a 5-minute TTL. Within that window, repeated calls re-use the cached prefix at ~10% of the input cost. For an eval suite of 200 tasks × 3 trials × 2 graders = 1200 calls, this is a 5-10x cost reduction.

Confirm it's working by reading `usage.cache_read_input_tokens` from the response — it shows up from the second call onward. Example 04 prints it.

## 5. Tradeoffs we made (and where you'd un-make them)

| Decision | Why | When to change |
|---|---|---|
| ThreadPool over asyncio | Composes with sync libs | When you need >100 concurrent trials |
| Pydantic models everywhere | JSONL serialization is free | If you replace JSONL with a real DB |
| One grader = one method | Easy to grok | If you want streaming partial scores |
| HTML report inlines CSS | Opens offline | If you build a dashboard service |
| `Task.expected` is a free-form dict | Different graders read different fields | If you want strict typing per grader |

## 6. When to outgrow this toolkit

You'll know it's time when:

- You have hundreds of tasks and want a UI for non-engineers to triage failures.
- You need versioned datasets with diffing.
- You're doing online evals against production traffic and want unified observability.
- You need cross-team dashboards that survive the people who built them.

At that point, look at:

- **Braintrust** — strongest at experiment tracking + production observability.
- **LangSmith** — best for teams already on LangChain.
- **Langfuse** — open-source, self-hostable. Pick if you have data-residency constraints.
- **Phoenix / Arize** — strongest for LLM tracing alongside evals.

The exit ramp is clean: your tasks are JSONL, your graders are Python, your transcripts are pydantic — all of which the frameworks above import natively.

## 7. Things you'll regret not doing

- **Not running the harness in CI.** Every PR should run the regression suite on a fixed subset. ~5 minutes.
- **Not pinning model versions.** A pass-rate change that's actually a model change wastes a day every time.
- **Storing raw transcripts.** Disk is cheap. Your future self will want them.
- **Reading transcripts only when something breaks.** Read 5 random ones every week.

## Self-check

1. Why are graders idempotent (or, when they aren't, what do you do)?
2. What does `cache_control: ephemeral` actually buy you on the LLM judge?
3. When would you switch from threads to asyncio in the harness?

## Next stop

- Want grader recipes? → [06-grader-cookbook.md](06-grader-cookbook.md)
- Want to see this on a hard task? → [`examples/06_multi_turn_support_agent.py`](../examples/06_multi_turn_support_agent.py)
- Want to know which framework to graduate to? → [09-frameworks-comparison.md](09-frameworks-comparison.md)
