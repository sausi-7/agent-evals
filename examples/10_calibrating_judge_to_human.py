"""10 — Calibrating an LLM judge against human labels. No API key required.

The point of this example is the *technique*, not specific scores. You:
1. Have humans grade a small calibration set.
2. Run your LLM judge on the same set.
3. Compute Cohen's kappa between the two.
4. If kappa < 0.6, your judge is unreliable — fix the rubric and re-run.

We use mocked human and judge grades here so you can see the math without
spending tokens. In production, replace `mock_human_grades` and
`mock_judge_grades` with real reads from your spreadsheet / API.

Read next: 11_full_suite_with_report.py
"""

from agent_evals.metrics import agreement


def main() -> None:
    # 20 calibration items. True = "passed", False = "failed".
    mock_human_grades = [
        True,  True,  False, True,  False,
        True,  True,  True,  False, True,
        False, True,  True,  False, True,
        True,  False, True,  True,  False,
    ]

    # Two candidate judges: one well-calibrated, one not.
    well_calibrated_judge = [
        True,  True,  False, True,  False,
        True,  True,  True,  False, True,
        False, True,  True,  False, False,  # disagrees on item 15
        True,  False, True,  True,  False,
    ]

    poorly_calibrated_judge = [
        True,  True,  True,  True,  True,    # too lenient — passes everything
        True,  True,  True,  True,  True,
        True,  True,  True,  True,  True,
        True,  True,  True,  True,  True,
    ]

    print("=== Well-calibrated judge ===")
    res = agreement(mock_human_grades, well_calibrated_judge)
    print(f"  raw agreement: {res['raw']:.2%}")
    print(f"  Cohen's kappa: {res['cohens_kappa']:.2f}  (>0.8 substantial, >0.6 acceptable, <0.4 poor)")

    print("\n=== Poorly calibrated judge (always says PASS) ===")
    res = agreement(mock_human_grades, poorly_calibrated_judge)
    print(f"  raw agreement: {res['raw']:.2%}")
    print(f"  Cohen's kappa: {res['cohens_kappa']:.2f}")
    print("  Note: high raw agreement (because most items pass) but kappa near zero — the judge")
    print("  is giving no signal beyond chance. Don't trust raw agreement alone.")


if __name__ == "__main__":
    main()
