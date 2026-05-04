"""Provider abstraction — Claude, OpenAI, Ollama behind one tiny interface.

Public API:

    from agent_evals.providers import get_provider, LLMProvider
    from agent_evals.providers import AnthropicProvider, OpenAIProvider, OllamaProvider

    # Auto-detect from env
    provider = get_provider()

    # Explicit
    provider = get_provider("openai", model="gpt-4o-mini")
    provider = get_provider("ollama", model="llama3.2")
"""

from agent_evals.providers.base import (
    ContentBlock,
    LLMProvider,
    NormalizedToolCall,
    ProviderResponse,
    ToolSpec,
    Turn,
)
from agent_evals.providers.factory import get_provider, list_available

# Lazy concrete-class imports so `pip install` doesn't need every SDK.
def __getattr__(name: str):
    if name == "AnthropicProvider":
        from agent_evals.providers.anthropic_provider import AnthropicProvider
        return AnthropicProvider
    if name == "OpenAIProvider":
        from agent_evals.providers.openai_provider import OpenAIProvider
        return OpenAIProvider
    if name == "OllamaProvider":
        from agent_evals.providers.ollama_provider import OllamaProvider
        return OllamaProvider
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "LLMProvider",
    "ProviderResponse",
    "Turn",
    "ContentBlock",
    "ToolSpec",
    "NormalizedToolCall",
    "get_provider",
    "list_available",
    "AnthropicProvider",
    "OpenAIProvider",
    "OllamaProvider",
]
