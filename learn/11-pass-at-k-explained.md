# pass@k and pass^k, Intuitively

**Who this is for:** Anyone who's read the words "pass@10" in a paper and wasn't sure exactly what they meant.

**What you'll learn:**
- What pass@k actually computes
- Why pass^k is a totally different question
- The coin-flip intuition that makes both stick
- When to report which one

---

## 1. The setup

You give an AI agent a task. Because LLMs are non-deterministic, you run it `n` times. Some pass, some fail. Say `c` out of `n` passed.

Now you want to estimate: **if a real user gives this task to the agent in production, how often will it work?**

Two questions hide inside that one:

- **"Does it work at least once if the user retries up to k times?"** — That's `pass@k`.
- **"Does it work every single time across k attempts?"** — That's `pass^k`.

Same agent, same data, very different numbers.

## 2. The coin-flip intuition

Imagine a coin that lands heads 70% of the time. Heads = success.

| Question | Math | Value |
|---|---|---|
| `pass@1` — heads in 1 flip | 0.7 | 0.70 |
| `pass@2` — heads at least once in 2 flips | 1 - 0.3² | 0.91 |
| `pass@5` — heads at least once in 5 flips | 1 - 0.3⁵ | 0.998 |
| `pass^1` — heads in 1 flip | 0.7 | 0.70 |
| `pass^2` — heads in BOTH flips | 0.7² | 0.49 |
| `pass^5` — heads in ALL 5 flips | 0.7⁵ | 0.17 |

`pass@k` rises with k because retries help. `pass^k` falls with k because every additional attempt is another chance to mess up.

## 3. The unbiased estimators (what the toolkit computes)

When you've actually run the agent — say `n=10` trials, `c=7` passes — and you want pass@k or pass^k *as if you'd only run k trials*, the unbiased formulas are:

```
pass@k(n, c, k) = 1 - C(n - c, k) / C(n, k)
pass^k(n, c, k) = C(c, k) / C(n, k)
```

These are the formulas in [`metrics.py`](../toolkit/src/agent_evals/metrics.py). They're "unbiased" because they correct for the fact that you observed n samples, not k.

A worked example: n=10, c=7, k=3.

- `pass@3` = 1 - C(3,3)/C(10,3) = 1 - 1/120 ≈ 0.992 (very likely to get one right in 3 tries)
- `pass^3` = C(7,3)/C(10,3) = 35/120 ≈ 0.292 (about 29% chance all 3 are right)

## 4. Which one to report

| Situation | Report |
|---|---|
| Coding agent solving puzzles; user retries until it works | `pass@k` for the k they typically retry |
| Customer-facing chat agent; every reply matters | `pass^k` for, say, k=5 or k=10 conversation turns |
| Research agent; one good answer is enough | `pass@k` for the k samples you generate |
| Critical workflow (refunds, deletions); cannot afford a single miss | `pass^k` with k chosen to match the real attempt count |
| Capability eval ("can we even do this?") | `pass@1` (= raw pass rate) |
| Comparing two model versions | Both, on the same `n`, side by side |

## 5. The trap

Most teams report only `pass@1` (raw pass rate) and assume "70% on the eval" means "users get a working answer 70% of the time."

That's only true if the user gets exactly one attempt. The moment they retry, `pass@2`, `pass@3` are the relevant numbers — and they're way higher. Conversely, if your agent runs unattended for many turns, the relevant number is `pass^k`, which is way *lower*.

**Pick the metric that matches how the user actually experiences your product.** If you can't tell from a board meeting which metric a team is reporting, they probably haven't thought about which they should be reporting.

## 6. Run it yourself

[`examples/09_pass_at_k_demo.py`](../examples/09_pass_at_k_demo.py) computes both for a stochastic agent at p ∈ {0.3, 0.5, 0.7, 0.9}, n=20, k ∈ {1, 5, 10}. Run it; the numbers will burn into your memory.

## Self-check

1. If `pass@1 = 0.7`, what's `pass@2` (assume independence)?
2. If `pass@1 = 0.7`, what's `pass^2`?
3. Which metric should a customer-support chatbot report?

## Next stop

- → [10-decision-tree.md](10-decision-tree.md) for the broader "which metric, when?" decision.
- → [`examples/09_pass_at_k_demo.py`](../examples/09_pass_at_k_demo.py) to see it in code.
