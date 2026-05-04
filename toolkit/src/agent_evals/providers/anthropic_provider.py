"""Anthropic provider — Claude (Sonnet, Haiku, Opus).

Lightweight wrapper around the official `anthropic` SDK. The message
format mirrors Anthropic's natively, so this is mostly a passthrough.
Prompt caching is wired up via `cache_control` on the system block.
"""

from __future__ import annotations

import os
from typing import Any

from agent_evals.providers.base import (
    ContentBlock,
    LLMProvider,
    NormalizedToolCall,
    ProviderResponse,
    ToolSpec,
    Turn,
)


class AnthropicProvider:
    name = "anthropic"

    def __init__(
        self,
        model: str | None = None,
        client: Any = None,
        api_key: str | None = None,
    ):
        from anthropic import Anthropic

        self.model = model or os.getenv("AGENT_EVALS_AGENT_MODEL", "claude-sonnet-4-6")
        self.client = client or Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))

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
        # Build system param
        if cache_system and system:
            system_param = [
                {"type": "text", "text": system, "cache_control": {"type": "ephemeral"}},
            ]
        else:
            system_param = system or ""

        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": max_tokens,
            "system": system_param,
            "messages": [self._turn_to_anthropic(t) for t in messages],
        }
        if tools:
            kwargs["tools"] = [
                {"name": t.name, "description": t.description, "input_schema": t.input_schema}
                for t in tools
            ]
        if temperature is not None:
            kwargs["temperature"] = temperature

        response = self.client.messages.create(**kwargs)

        # Extract text + tool calls from content blocks
        text_parts: list[str] = []
        tool_calls: list[NormalizedToolCall] = []
        for block in response.content:
            if getattr(block, "type", None) == "text":
                text_parts.append(block.text)
            elif getattr(block, "type", None) == "tool_use":
                tool_calls.append(NormalizedToolCall(
                    id=block.id, name=block.name, arguments=dict(block.input)
                ))

        stop_reason = {
            "end_turn": "end",
            "tool_use": "tool_use",
            "max_tokens": "max_tokens",
            "stop_sequence": "end",
        }.get(response.stop_reason, "other")

        usage = response.usage
        return ProviderResponse(
            text="".join(text_parts),
            tool_calls=tool_calls,
            stop_reason=stop_reason,  # type: ignore[arg-type]
            input_tokens=getattr(usage, "input_tokens", 0) or 0,
            output_tokens=getattr(usage, "output_tokens", 0) or 0,
            cached_tokens=getattr(usage, "cache_read_input_tokens", 0) or 0,
            raw=response,
        )

    @staticmethod
    def _turn_to_anthropic(turn: Turn) -> dict[str, Any]:
        if isinstance(turn.content, str):
            return {"role": turn.role, "content": turn.content}
        # Block list
        out_blocks: list[dict[str, Any]] = []
        for b in turn.content:
            if b.type == "text":
                out_blocks.append({"type": "text", "text": b.text or ""})
            elif b.type == "tool_use":
                out_blocks.append({
                    "type": "tool_use",
                    "id": b.id,
                    "name": b.name,
                    "input": b.input or {},
                })
            elif b.type == "tool_result":
                out_blocks.append({
                    "type": "tool_result",
                    "tool_use_id": b.tool_use_id,
                    "content": b.content or "",
                })
        return {"role": turn.role, "content": out_blocks}


# Type-check that we satisfy the protocol
_: LLMProvider = AnthropicProvider.__new__(AnthropicProvider)  # noqa: E305
