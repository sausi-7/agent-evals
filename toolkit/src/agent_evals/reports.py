"""Self-contained HTML report.

Inline CSS, no JS framework, no external assets — opens offline. The
report shows aggregate pass rate, per-task summaries with collapsible
trial details, and grader breakdowns.
"""

from __future__ import annotations

import html
import time
from pathlib import Path

from agent_evals.harness import RunResult


def write_html_report(result: RunResult, path: str | Path, title: str = "Eval Report") -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_render(result, title), encoding="utf-8")
    return path


def write_markdown_report(result: RunResult, path: str | Path, title: str = "Eval Report") -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_render_markdown(result, title), encoding="utf-8")
    return path


def _render(result: RunResult, title: str) -> str:
    by_task = result.by_task()
    overall = result.overall_pass_rate()
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    rows = []
    for task_id, trials in by_task.items():
        passed = sum(t.passed for t in trials)
        total = len(trials)
        rate = passed / total if total else 0
        klass = "pass" if rate == 1 else ("fail" if rate == 0 else "partial")
        details = _trial_details_html(task_id, trials)
        rows.append(
            f'<tr class="{klass}">'
            f'<td><details><summary>{html.escape(task_id)}</summary>{details}</details></td>'
            f'<td class="num">{passed}/{total}</td>'
            f'<td class="num">{rate:.0%}</td>'
            f"</tr>"
        )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
:root {{ color-scheme: light dark; }}
body {{ font-family: -apple-system, system-ui, sans-serif; max-width: 1100px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }}
h1 {{ margin-bottom: 0; }}
.meta {{ color: #6a737d; margin-bottom: 1.5rem; font-size: 0.95rem; }}
.summary {{ display: flex; gap: 1rem; margin: 1rem 0 2rem; flex-wrap: wrap; }}
.card {{ background: #f6f8fa; padding: 1rem 1.5rem; border-radius: 8px; }}
.card .v {{ font-size: 1.6rem; font-weight: 700; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ padding: 0.5rem 0.75rem; border-bottom: 1px solid #d0d7de; text-align: left; }}
th {{ background: #f6f8fa; }}
tr.pass td {{ background: #e7f5ec; }}
tr.fail td {{ background: #fbeaea; }}
tr.partial td {{ background: #fff5d8; }}
td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
details summary {{ cursor: pointer; font-weight: 500; }}
details details {{ margin-left: 1rem; margin-top: 0.5rem; }}
.trial {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; background: #fafbfc; padding: 0.75rem; border-radius: 6px; margin-top: 0.5rem; white-space: pre-wrap; }}
.grade {{ margin-top: 0.5rem; padding: 0.5rem; border-left: 3px solid #6a737d; }}
.grade.pass {{ border-color: #2ea44f; }}
.grade.fail {{ border-color: #cf222e; }}
@media (prefers-color-scheme: dark) {{
  body {{ background: #0d1117; color: #c9d1d9; }}
  .card, th {{ background: #161b22; }}
  tr.pass td {{ background: #133b1b; }}
  tr.fail td {{ background: #3b1313; }}
  tr.partial td {{ background: #3b3013; }}
  .trial {{ background: #161b22; }}
}}
</style></head><body>
<h1>{html.escape(title)}</h1>
<div class="meta">Generated {timestamp}</div>
<div class="summary">
  <div class="card"><div>Overall pass rate</div><div class="v">{overall:.0%}</div></div>
  <div class="card"><div>Trials</div><div class="v">{len(result.graded_trials)}</div></div>
  <div class="card"><div>Tasks</div><div class="v">{len(by_task)}</div></div>
</div>
<table>
<thead><tr><th>Task</th><th class="num">Trials passed</th><th class="num">Pass rate</th></tr></thead>
<tbody>
{''.join(rows)}
</tbody></table>
</body></html>"""


def _trial_details_html(task_id: str, trials) -> str:
    blocks = []
    for gt in trials:
        verdict = "PASS" if gt.passed else "FAIL"
        out = html.escape(gt.trial.transcript.final_output[:1000])
        grades_html = ""
        for g in gt.grades:
            klass = "pass" if g.passed else "fail"
            grades_html += (
                f'<div class="grade {klass}">'
                f'<b>{html.escape(g.grader_name)}</b>: '
                f'{verdict_word(g.passed)} '
                f'(score {g.score:.2f}) — {html.escape(g.rationale)}</div>'
            )
        blocks.append(
            f'<details><summary>trial {gt.trial.trial_index} — {verdict}</summary>'
            f'<div class="trial">{out}</div>{grades_html}</details>'
        )
    return "".join(blocks)


def verdict_word(passed: bool) -> str:
    return "✓" if passed else "✗"


def _render_markdown(result: RunResult, title: str) -> str:
    lines = [f"# {title}", "", result.summary(), ""]
    lines.append("| Task | Pass rate |")
    lines.append("| --- | ---: |")
    for task_id, rate in result.task_pass_rates().items():
        lines.append(f"| {task_id} | {rate:.0%} |")
    return "\n".join(lines) + "\n"
