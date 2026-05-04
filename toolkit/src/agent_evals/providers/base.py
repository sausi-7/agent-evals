"""The LLMProvider protocol — the single seam every agent and grader uses.

Three concrete implementations live in this folder:

  - AnthropicProvider  → Claude (Sonnet, Haiku, Opus)
  - OpenAIProvider     → GPT-4o, GPT-4o-mini, GPT-5-class
  - OllamaProvider     → local models (llama3.x, qwen, mistral, ...)

The contract:

  provider.complete(system, messages, tools=...) -> ProviderResponse

Where `messages` follows our own normalized shape (see `Turn` below) and the
provider translates internally. ProviderResponse is the same shape across
providers, so the agent loop is provider-agnostic.

Why a protocol and not a base class? Each provider is small enough that
inheritance buys nothing. Composition + a typed protocol is plenty.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Protocol, runtime_checkable


# ---- Normalized message shape (mirrors Anthropic's, easy to translate) ----

@dataclass
class ContentBlock:
    """One piece of a message. Mirrors Anthropic's tool-use shape so we
    don't have to translate when calling Anthropic; OpenAI/Ollama
    providers translate to/from this internally."""

    type: Literal["text", "tool_use", "tool_result"]
    text: str | None = None
    # for tool_use:
    id: str | None = None
    name: str | None = None
    input: dict[str, Any] | None = None
    # for tool_result:
    tool_use_id: str | None = None
    content: str | None = None


@dataclass
class Turn:
    """One message in the conversation."""

    role: Literal["user", "assistant"]
    content: str | list[ContentBlock]


@dataclass
class ToolSpec:
    """A tool the agent can call. Provider translates to native shape."""

    name: str
    description: str
    input_schema: dict[str, Any]


@dataclass
class NormalizedToolCall:
    """A single tool call the model wants to make."""

    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class ProviderResponse:
    """One LLM call's response, normalized."""

    text: str = ""
    tool_calls: list[NormalizedToolCall] = field(default_factory=list)
    stop_reason: Literal["end", "tool_use", "max_tokens", "other"] = "end"
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0
    raw: Any = None


@runtime_checkable
class LLMProvider(Protocol):
    """The contract every provider implements."""

    name: str
    model: str

    def complete(
        self,
        system: str,
        messages: list[Turn],
        *,
        tools: list[ToolSpec] | None = None,
        max_tokens: int = 1024,
        temperature: float | None = None,
        cache_system: bool = False,
    ) -> ProviderResponse:
        """Run one chat completion and return a normalized response.

        `cache_system=True` requests prompt-caching of the system prompt.
        Anthropic supports this natively (via cache_control); OpenAI does
        it automatically and the flag is a no-op; Ollama ignores it.
        """
        ...
