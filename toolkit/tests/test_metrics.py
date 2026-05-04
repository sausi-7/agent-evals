import pytest

from agent_evals.metrics import agreement, pass_at_k, pass_pow_k


# --- pass@k --------------------------------------------------------------------

def test_pass_at_k_one_of_one():
    assert pass_at_k(1, 1, 1) == 1.0


def test_pass_at_k_zero_passes():
    assert pass_at_k(10, 0, 1) == 0.0


def test_pass_at_k_grows_with_k():
    # 5/10 trials pass → pass@1 ≈ 0.5, pass@5 should be much higher
    assert pass_at_k(10, 5, 1) == 0.5
    assert pass_at_k(10, 5, 5) > pass_at_k(10, 5, 1)


def test_pass_at_k_validates():
    with pytest.raises(ValueError):
        pass_at_k(1, 0, 2)
    with pytest.raises(ValueError):
        pass_at_k(10, 11, 1)


# --- pass^k --------------------------------------------------------------------

def test_pass_pow_k_all_pass_is_one():
    assert pass_pow_k(10, 10, 5) == 1.0


def test_pass_pow_k_shrinks_with_k():
    assert pass_pow_k(10, 7, 1) == 0.7
    assert pass_pow_k(10, 7, 1) > pass_pow_k(10, 7, 5)


def test_pass_pow_k_zero_when_too_few_passes():
    assert pass_pow_k(10, 2, 5) == 0.0


# --- agreement -----------------------------------------------------------------

def test_agreement_perfect():
    a = [True, False, True, False]
    res = agreement(a, a)
    assert res["raw"] == 1.0
    assert res["cohens_kappa"] == 1.0


def test_agreement_zero_kappa():
    # Both raters say True 50% of the time, agree on half (chance level).
    a = [True, True, False, False]
    b = [True, False, True, False]
    res = agreement(a, b)
    assert res["raw"] == 0.5
    # 50% raw with 50% expected by chance ⇒ kappa ≈ 0
    assert -0.001 < res["cohens_kappa"] < 0.001


def test_agreement_length_mismatch():
    with pytest.raises(ValueError):
        agreement([True], [True, False])
