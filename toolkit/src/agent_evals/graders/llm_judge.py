"""LLM-judge grader with rubric-based scoring.

Provider-agnostic: works with Claude, OpenAI, or Ollama. The rubric is
sent as a `cache_system=True` block, which on Anthropic translates to
explicit `cache_control` (~10x cost reduction on repeat calls), on OpenAI
benefits from automatic prefix caching, and on Ollama is a no-op.

The judge returns strict JSON with per-dimension scores + a verdict, and
honors an "Unknown" escape hatch for malformed inputs.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

from agent_evals.graders.base import BaseGrader, GradeResult
from agent_evals.providers import LLMProvider, Turn, get_provider
from agent_evals.tasks import Task, Transcript


JUDGE_SYSTEM = """You are an evaluation judge. You read a rubric and a transcript, then return a JSON verdict.

Rules:
- Score each rubric dimension on a 0-5 integer scale (0=fails, 5=excellent).
- Compute `passed = true` only if every dimension scores at the threshold or above.
- If the rubric or transcript is malformed/unclear, set `passed=false` and add `"unknown": true` with a reason.
- Return ONLY a single JSON object, no preamble, no markdown.

Required output schema:
{
  "scores": { "<dimension_name>": <int 0-5>, ... },
  "passed": <bool>,
  "rationale": "<one or two sentences>",
  "unknown": <bool, optional>
}
"""


def _default_judge_provider() -> LLMProvider:
    """Build a judge provider, preferring small/cheap models."""
    explicit = os.getenv("AGENT_EVALS_JUDGE_PROVIDER")
    if explicit:
        return get_provider(explicit)
    # Auto-detect with cheap defaults
    if os.getenv("ANTHROPIC_API_KEY"):
        from agent_evals.providers.anthropic_provider import AnthropicProvider
        return AnthropicProvider(
            model=os.getenv("AGENT_EVALS_JUDGE_MODEL", "claude-haiku-4-5-20251001")
        )
    if os.getenv("OPENAI_API_KEY"):
        from agent_evals.providers.openai_provider import OpenAIProvider
        return OpenAIProvider(model=os.getenv("AGENT_EVALS_JUDGE_MODEL", "gpt-4o-mini"))
    from agent_evals.providers.ollama_provider import OllamaProvider
    return OllamaProvider(model=os.getenv("AGENT_EVALS_JUDGE_MODEL", "llama3.2"))


class LLMJudge(BaseGrader):
    """Rubric-based judge.

    `rubric` is a stable string describing the dimensions and what each
    score level means. It's sent in the system prompt with cache_system=True
    so repeat calls within the cache TTL are dramatically cheaper on Anthropic.

    `pass_threshold` is the minimum score on every dimension required to
    return passed=True (default 4 of 5).
    """

    name = "llm_judge"

    def __init__(
        self,
        rubric: str,
        pass_threshold: int = 4,
        provider: LLMProvider | None = None,
        name: str | None = None,
    ):
        super().__init__(name=name)
        self.rubric = rubric.strip()
        self.pass_threshold = pass_threshold
        self.provider = provider or _default_judge_provider()
        self._system = (
            f"{JUDGE_SYSTEM}\n\n<rubric>\n{self.rubric}\n</rubric>\n\n"
            f"Pass threshold: every dimension must score >= {self.pass_threshold}."
        )

    def grade(self, task: Task, transcript: Transcript) -> GradeResult:
        user_message = self._format_user_message(task, transcript)

        response = self.provider.complete(
            system=self._system,
            messages=[Turn(role="user", content=user_message)],
            max_tokens=512,
            cache_system=True,  # Anthropic caches; OpenAI auto-caches; Ollama ignores.
        )

        raw = response.text or ""
        verdict = _parse_verdict(raw)
        if verdict is None:
            return GradeResult(
                grader_name=self.name,
                passed=False,
                score=0.0,
                rationale=f"judge returned unparseable output: {raw[:200]!r}",
                details={"raw": raw, "provider": self.provider.name, "model": self.provider.model},
            )

        scores = verdict.get("scores", {})
        if not scores:
            return GradeResult(
                grader_name=self.name,
                passed=False,
                score=0.0,
                rationale="judge returned no scores",
                details={"verdict": verdict, "provider": self.provider.name},
            )

        avg = sum(scores.values()) / (len(scores) * 5)
        passed = bool(verdict.get("passed", False)) and not verdict.get("unknown", False)

        return GradeResult(
            grader_name=self.name,
            passed=passed,
            score=avg,
            rationale=str(verdict.get("rationale", "")),
            details={
                "scores": scores,
                "verdict": verdict,
                "provider": self.provider.name,
                "model": self.provider.model,
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "cached_tokens": response.cached_tokens,
            },
        )

    @staticmethod
    def _format_user_message(task: Task, transcript: Transcript) -> str:
        return (
            f"<task>\n{task.prompt}\n</task>\n\n"
            f"<transcript>\n{transcript.final_output}\n</transcript>\n\n"
            "Return your JSON verdict now."
        )


def _parse_verdict(raw: str) -> dict[str, Any] | None:
    """Extract the first JSON object from `raw`. Tolerates leading/trailing junk."""
    raw = raw.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
    return None
