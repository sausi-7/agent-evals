# Evals in CI — Make Them Run on Every PR

**Who this is for:** Engineers who've shipped a few evals and want them gating merges, not living in a notebook nobody runs.

**What you'll learn:**
- Why CI evals catch what local evals never will
- A working GitHub Actions workflow you can copy
- How to keep CI fast and cheap while still meaningful
- The two patterns: "smoke suite on every PR" + "full suite nightly"

---

## 1. Why CI

Local evals catch the bugs you go looking for. CI evals catch the ones you didn't. The point isn't to grade every PR exhaustively — it's to put a tripwire in front of "the model upgrade silently regressed on `refund-flow-03`."

A healthy split:

- **Smoke suite — every PR.** ~10 fast tasks, ~30 seconds, must pass before merge.
- **Full suite — nightly on main.** ~200 tasks, ~10 minutes, posts a report to Slack/email and opens an issue if pass rate drops.

## 2. A working GitHub Actions workflow

Drop this at `.github/workflows/evals.yml`:

```yaml
name: Evals
on:
  pull_request:
    paths:
      - "src/**"
      - "prompts/**"
      - "datasets/regression_smoke.jsonl"
  schedule:
    - cron: "0 3 * * *"   # nightly 3am UTC

jobs:
  smoke:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"
      - run: pip install -e "toolkit[anthropic]"
      - name: Run smoke suite
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          AGENT_EVALS_AGENT_MODEL: claude-sonnet-4-6
          AGENT_EVALS_JUDGE_MODEL: claude-haiku-4-5-20251001
        run: |
          agent-evals run datasets/regression_smoke.jsonl \
            --max-tasks 20 \
            --report reports/smoke.html
      - uses: actions/upload-artifact@v4
        with:
          name: smoke-report
          path: reports/smoke.html

  full:
    if: github.event_name == 'schedule'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"
      - run: pip install -e "toolkit[anthropic]"
      - name: Run full regression suite
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          agent-evals run datasets/regression_full.jsonl \
            --report reports/full-$(date +%Y%m%d).html
      - name: Notify Slack on regression
        if: failure()
        run: |
          curl -X POST -H 'Content-type: application/json' \
            --data '{"text":"❌ Nightly eval suite failed — check the artifact."}' \
            ${{ secrets.SLACK_WEBHOOK }}
```

## 3. Keeping CI fast

A few things that compound:

| Lever | Effect |
|---|---|
| Pin the agent and judge model versions in env | No accidental version drift between runs |
| Use a small, cheap judge (Haiku, gpt-4o-mini) | 5–10x cost reduction with similar reliability |
| Prompt-cache the rubric (default in this toolkit) | ~10x cost on repeated calls within 5-min TTL |
| Subset the smoke dataset, full dataset only at night | PR feedback in <1 min |
| `trials_per_task=1` for smoke, `=5` for nightly | Catches noise without slowing PRs |
| Parallelism via `--workers` | Linear speedup until you hit rate limits |

Order-of-magnitude budget: 20 tasks × 1 trial × 1 grader (judge with cached rubric) on Anthropic ≈ **$0.05 per PR**. Worth it.

## 4. Failing the build vs. warning

CI evals shouldn't be all-or-nothing. Suggested tiers:

```python
# In a tiny ci_check.py invoked at the end:
if result.overall_pass_rate() < 0.85:
    sys.exit(1)            # block the merge
elif result.overall_pass_rate() < 0.95:
    print("::warning::Eval pass rate dropped to {result.overall_pass_rate():.0%}")
    sys.exit(0)
sys.exit(0)
```

The 85% / 95% thresholds aren't sacred — pick whatever your team agrees represents "broken" vs. "noisy." Write the chosen numbers down somewhere with a one-line rationale.

## 5. The diff trick

When the suite drops from 96% to 89%, you want to know *which* tasks regressed, not just the new number. Compare the latest run's JSONL against the previous on `task_id` + `passed`:

```bash
# Show task IDs that flipped from pass to fail
jq -r 'select(.passed) | .trial.task_id' runs/run-prev.jsonl | sort > /tmp/prev-pass
jq -r 'select(.passed) | .trial.task_id' runs/run-cur.jsonl  | sort > /tmp/cur-pass
comm -23 /tmp/prev-pass /tmp/cur-pass
```

A 2-line script wrapping this and posting to your PR comment is one of the highest-leverage tools you'll build in your eval program. (The toolkit doesn't ship one because every team's "where do I post?" is different.)

## 6. Common mistakes

- **Storing the API key in the repo.** Use GitHub Actions secrets. Always.
- **Letting CI auto-update model versions.** Pin them. A pass-rate change that's actually a model change wastes a day every time.
- **Forgetting the cost ceiling.** A runaway eval can burn $50 in 10 minutes. Set a `--max-tasks` cap and a budget alert on your Anthropic/OpenAI account.
- **Running the full suite on every PR.** Nobody waits 10 minutes for CI. Smoke on PR, full at night.

## Self-check

1. Why split into smoke and full suites instead of running everything on every PR?
2. Where do you set the model version, and why does that matter?
3. What does the diff trick actually compare?

## Next stop

- → [`templates/eval-spec-template.md`](../templates/eval-spec-template.md) — the PRD section that names the suite CI runs.
- → [12-providers-and-keys.md](12-providers-and-keys.md) — the env vars CI needs.
- → [05-for-engineers.md](05-for-engineers.md) — the harness internals you'd extend if your CI need outgrows the basic loop.
