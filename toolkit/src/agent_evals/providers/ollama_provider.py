"""Ollama provider — local models, no API key, no cost.

Ollama exposes an OpenAI-compatible endpoint at /v1, so we reuse the
OpenAI provider with a custom base_url. Default model is llama3.2 since
it's small enough to fit in 8GB RAM. Tool use requires a tool-capable
model (llama3.1+, qwen2.5-coder, mistral-nemo, etc.).

To run:

    # in another terminal
    ollama serve
    ollama pull llama3.2

    # back in your eval script
    from agent_evals.providers import OllamaProvider
    provider = OllamaProvider()  # defaults: llama3.2 @ http://localhost:11434

If your Ollama is on a different host, set OLLAMA_HOST=http://192.168.1.x:11434
"""

from __future__ import annotations

import os

from agent_evals.providers.base import LLMProvider
from agent_evals.providers.openai_provider import OpenAIProvider


class OllamaProvider(OpenAIProvider):
    name = "ollama"
    DEFAULT_MODEL = "llama3.2"
    DEFAULT_HOST = "http://localhost:11434"

    def __init__(
        self,
        model: str | None = None,
        host: str | None = None,
        client=None,
    ):
        host = host or os.getenv("OLLAMA_HOST", self.DEFAULT_HOST)
        # Ollama's OpenAI-compatible endpoint lives at /v1
        if not host.endswith("/v1"):
            base_url = host.rstrip("/") + "/v1"
        else:
            base_url = host
        model = model or os.getenv("AGENT_EVALS_AGENT_MODEL_OLLAMA", self.DEFAULT_MODEL)
        # Ollama doesn't validate the API key — pass any string
        super().__init__(model=model, client=client, api_key="ollama-local", base_url=base_url)


_: LLMProvider = OllamaProvider.__new__(OllamaProvider)  # noqa: E305
