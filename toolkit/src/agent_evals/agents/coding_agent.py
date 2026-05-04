"""A coding agent: writes Python that should pass provided unit tests.

Provider-agnostic — works with Claude, OpenAI, or local Ollama models.
The grader (in `examples/08_coding_agent_eval.py`) runs the produced
code in a subprocess and reports pass/fail.
"""

from __future__ import annotations

import time

from agent_evals.providers import LLMProvider, Turn, get_provider
from agent_evals.tasks import Message, Task, Transcript

CODING_SYSTEM = """You are a Python programmer. Write clean, correct code that passes the provided tests.

Rules:
- Return ONLY the function implementation as a single fenced ```python ... ``` block.
- Do not include the tests, imports beyond standard library, or explanations.
- Don't print anything; the harness will run your code with the tests.
"""


class CodingAgent:
    def __init__(
        self,
        max_tokens: int = 1024,
        provider: LLMProvider | None = None,
    ):
        self.max_tokens = max_tokens
        self.provider = provider or get_provider()

    def __call__(self, task: Task) -> Transcript:
        transcript = Transcript()
        transcript.append(Message(role="system", content=CODING_SYSTEM))
        transcript.append(Message(role="user", content=task.prompt))

        start = time.perf_counter()
        response = self.provider.complete(
            system=CODING_SYSTEM,
            messages=[Turn(role="user", content=task.prompt)],
            max_tokens=self.max_tokens,
        )
        transcript.latency_ms = (time.perf_counter() - start) * 1000

        text = response.text
        code = _extract_code(text)
        transcript.append(Message(role="assistant", content=text))
        transcript.final_output = code
        transcript.input_tokens = response.input_tokens
        transcript.output_tokens = response.output_tokens
        return transcript


def _extract_code(text: str) -> str:
    """Strip ```python ... ``` fences. If none found, return text as-is."""
    if "```" not in text:
        return text.strip()
    parts = text.split("```")
    for chunk in parts[1::2]:
        chunk = chunk.lstrip()
        if chunk.startswith("python"):
            chunk = chunk[len("python"):].lstrip("\n")
        return chunk.rstrip()
    return text.strip()
