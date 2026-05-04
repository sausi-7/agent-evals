"""The simplest possible agent: one prompt → one response.

Provider-agnostic: works with Claude, OpenAI, or Ollama out of the box.
Pass `provider=` explicitly, or omit it to auto-detect from env.
"""

from __future__ import annotations

import time

from agent_evals.providers import LLMProvider, Turn, get_provider
from agent_evals.tasks import Message, Task, Transcript


class ChatAgent:
    """A single-call chat agent. Useful for evaluating raw model behavior."""

    def __init__(
        self,
        system: str = "You are a helpful, concise assistant.",
        max_tokens: int = 1024,
        provider: LLMProvider | None = None,
    ):
        self.system = system
        self.max_tokens = max_tokens
        self.provider = provider or get_provider()

    def __call__(self, task: Task) -> Transcript:
        transcript = Transcript()
        transcript.append(Message(role="system", content=self.system))
        transcript.append(Message(role="user", content=task.prompt))

        start = time.perf_counter()
        response = self.provider.complete(
            system=self.system,
            messages=[Turn(role="user", content=task.prompt)],
            max_tokens=self.max_tokens,
        )
        transcript.latency_ms = (time.perf_counter() - start) * 1000

        transcript.append(Message(role="assistant", content=response.text))
        transcript.final_output = response.text
        transcript.input_tokens = response.input_tokens
        transcript.output_tokens = response.output_tokens
        transcript.cached_tokens = response.cached_tokens
        return transcript
