"""Metrics for non-deterministic agent evaluation.

The two stars: `pass_at_k` and `pass_pow_k`. Both are unbiased estimators
following the definitions in the OpenAI Codex paper, applied to whatever
"pass" means for your grader.

Also exposes `agreement` for calibrating LLM judges against humans.
"""

from __future__ import annotations

from math import comb


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k from `c` correct trials in `n` attempts.

    Formula: 1 - C(n-c, k) / C(n, k). When `n - c < k` (not enough wrong
    answers to "miss" all k), pass@k is 1.0 trivially.

    Args:
        n: total trials run for this task.
        c: number of those trials that passed.
        k: number of attempts the agent gets in production.

    Returns:
        Estimated probability of at least one pass in k attempts.
    """
    if n < k:
        raise ValueError(f"n ({n}) must be >= k ({k})")
    if c < 0 or c > n:
        raise ValueError(f"c ({c}) must be in [0, n]")
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def pass_pow_k(n: int, c: int, k: int) -> float:
    """Unbiased pass^k from `c` correct trials in `n` attempts.

    pass^k = probability that all k attempts pass. Formula: C(c, k) / C(n, k).
    When `c < k`, pass^k is 0 trivially.

    Args:
        n: total trials run for this task.
        c: number of those trials that passed.
        k: number of independent attempts.

    Returns:
        Estimated probability of all k attempts passing.
    """
    if n < k:
        raise ValueError(f"n ({n}) must be >= k ({k})")
    if c < 0 or c > n:
        raise ValueError(f"c ({c}) must be in [0, n]")
    if c < k:
        return 0.0
    return comb(c, k) / comb(n, k)


def agreement(rater_a: list[bool], rater_b: list[bool]) -> dict[str, float]:
    """Inter-annotator agreement between two raters.

    Returns:
        - `raw`: fraction of items where the raters agreed.
        - `cohens_kappa`: chance-corrected agreement; 1.0 = perfect, 0 = chance.
    """
    if len(rater_a) != len(rater_b):
        raise ValueError("raters must have same length")
    n = len(rater_a)
    if n == 0:
        return {"raw": 1.0, "cohens_kappa": 1.0}

    raw = sum(a == b for a, b in zip(rater_a, rater_b)) / n

    # Cohen's kappa for two raters with binary categories.
    a_pos = sum(rater_a) / n
    b_pos = sum(rater_b) / n
    p_e = a_pos * b_pos + (1 - a_pos) * (1 - b_pos)
    if abs(1 - p_e) < 1e-9:
        kappa = 1.0  # all agreement is by chance, no disagreement possible
    else:
        kappa = (raw - p_e) / (1 - p_e)
    return {"raw": raw, "cohens_kappa": kappa}
