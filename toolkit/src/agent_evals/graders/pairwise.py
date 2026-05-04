"""Pairwise judge: "Is response A or B better?"

Pairwise judging is often more reliable than absolute rubric scoring
because both humans and LLMs are better at comparison than calibration.
Use this when you have two model variants or two prompts and want to
know which wins.

Provider-agnostic — works with Claude, OpenAI, or Ollama.
"""

from __future__ import annotations

from agent_evals.graders.base import BaseGrader, GradeResult
from agent_evals.graders.llm_judge import _default_judge_provider, _parse_verdict
from agent_evals.providers import LLMProvider, Turn
from agent_evals.tasks import Task, Transcript


PAIRWISE_SYSTEM = """You are an evaluation judge comparing two responses to the same task.

Rules:
- Read the task and both responses.
- Decide which is better against the rubric: "A", "B", or "tie".
- Avoid position bias — judge on content, not order.
- Return ONLY a JSON object: {"winner": "A"|"B"|"tie", "rationale": "<one sentence>"}.
"""


class PairwiseJudge(BaseGrader):
    """Compares the trial under test against `task.expected['baseline']`.

    The trial passes iff its output is judged better than (or tied with)
    the baseline.
    """

    name = "pairwise_judge"

    def __init__(
        self,
        rubric: str,
        baseline_field: str = "baseline",
        provider: LLMProvider | None = None,
        name: str | None = None,
    ):
        super().__init__(name=name)
        self.rubric = rubric.strip()
        self.baseline_field = baseline_field
        self.provider = provider or _default_judge_provider()
        self._system = f"{PAIRWISE_SYSTEM}\n\n<rubric>\n{self.rubric}\n</rubric>"

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        baseline = str(task.expected.get(self.baseline_field, ""))
        if not baseline:
            return GradeResult(
                grader_name=self.name,
                passed=False,
                score=0.0,
                rationale="no baseline output in task.expected[baseline]",
            )

        user_msg = (
            f"<task>\n{task.prompt}\n</task>\n\n"
            f"<response_A>\n{transcript.final_output}\n</response_A>\n\n"
            f"<response_B>\n{baseline}\n</response_B>\n\n"
            "Return your JSON verdict now."
        )

        response = self.provider.complete(
            system=self._system,
            messages=[Turn(role="user", content=user_msg)],
            max_tokens=300,
            cache_system=True,
        )

        raw = response.text or ""
        verdict = _parse_verdict(raw)
        if verdict is None:
            return GradeResult(
                grader_name=self.name,
                passed=False,
                score=0.0,
                rationale=f"unparseable judge output: {raw[:200]!r}",
            )
        winner = verdict.get("winner")
        passed = winner in ("A", "tie")
        score = 1.0 if winner == "A" else 0.5 if winner == "tie" else 0.0
        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=score,
            rationale=str(verdict.get("rationale", "")),
            details={"winner": winner, "verdict": verdict, "provider": self.provider.name},
        )
