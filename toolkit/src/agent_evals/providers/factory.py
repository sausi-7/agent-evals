"""Provider factory + auto-detection.

`get_provider()` with no args inspects the environment and returns the
best available provider, in this order of preference:

  1. AGENT_EVALS_PROVIDER env var (explicit override: "anthropic" | "openai" | "ollama")
  2. ANTHROPIC_API_KEY set      → AnthropicProvider
  3. OPENAI_API_KEY set         → OpenAIProvider
  4. fall back to Ollama        → OllamaProvider (assumes localhost:11434)

You can also pass an explicit name + kwargs:

    get_provider("openai", model="gpt-4o")
    get_provider("ollama", model="qwen2.5:14b", host="http://10.0.0.5:11434")
"""

from __future__ import annotations

import os
from typing import Any

from agent_evals.providers.base import LLMProvider


def get_provider(name: str | None = None, **kwargs: Any) -> LLMProvider:
    """Return an LLMProvider instance, auto-detecting if `name` is None."""
    name = name or os.getenv("AGENT_EVALS_PROVIDER")

    if name is None:
        if os.getenv("ANTHROPIC_API_KEY"):
            name = "anthropic"
        elif os.getenv("OPENAI_API_KEY"):
            name = "openai"
        else:
            name = "ollama"  # last resort — assumes local Ollama is running

    name = name.lower()
    if name == "anthropic":
        from agent_evals.providers.anthropic_provider import AnthropicProvider
        return AnthropicProvider(**kwargs)
    if name == "openai":
        from agent_evals.providers.openai_provider import OpenAIProvider
        return OpenAIProvider(**kwargs)
    if name == "ollama":
        from agent_evals.providers.ollama_provider import OllamaProvider
        return OllamaProvider(**kwargs)

    raise ValueError(
        f"unknown provider {name!r}. Use one of: anthropic, openai, ollama."
    )


def list_available() -> dict[str, str]:
    """Return a dict {provider_name: status} describing what's reachable.

    Useful for the CLI to show the user what they can run today.
    """
    out: dict[str, str] = {}
    out["anthropic"] = "ready" if os.getenv("ANTHROPIC_API_KEY") else "missing ANTHROPIC_API_KEY"
    out["openai"] = "ready" if os.getenv("OPENAI_API_KEY") else "missing OPENAI_API_KEY"
    out["ollama"] = f"trying {os.getenv('OLLAMA_HOST', 'http://localhost:11434')}"
    return out
