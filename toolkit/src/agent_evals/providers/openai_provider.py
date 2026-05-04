"""OpenAI provider — GPT-4o, GPT-4o-mini, GPT-5-class, etc.

Uses the official `openai` SDK. Translates our normalized message shape
to OpenAI's chat-completions format.

OpenAI does prompt-prefix caching automatically (no flag), so
`cache_system=True` is a no-op signal here.
"""

from __future__ import annotations

import json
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


class OpenAIProvider:
    name = "openai"
    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(
        self,
        model: str | None = None,
        client: Any = None,
        api_key: str | None = None,
        base_url: str | None = None,
    ):
        from openai import OpenAI

        self.model = model or os.getenv("AGENT_EVALS_AGENT_MODEL_OPENAI", self.DEFAULT_MODEL)
        self.client = client or OpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY") or "ollama-placeholder",
            base_url=base_url,
        )

    def complete(
        self,
        system: str,
        messages: list[Turn],
        *,
        tools: list[ToolSpec] | None = None,
        max_tokens: int = 1024,
        temperature: float | None = None,
        cache_system: bool = False,  # OpenAI auto-caches prefix; flag is a hint
    ) -> ProviderResponse:
        oai_messages = self._build_messages(system, messages)

        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": oai_messages,
            "max_tokens": max_tokens,
        }
        if temperature is not None:
            kwargs["temperature"] = temperature
        if tools:
            kwargs["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.input_schema,
                    },
                }
                for t in tools
            ]

        response = self.client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        msg = choice.message

        text = msg.content or ""
        tool_calls: list[NormalizedToolCall] = []
        if getattr(msg, "tool_calls", None):
            for tc in msg.tool_calls:
                try:
                    args = json.loads(tc.function.arguments) if tc.function.arguments else {}
                except json.JSONDecodeError:
                    args = {"_raw": tc.function.arguments}
                tool_calls.append(NormalizedToolCall(id=tc.id, name=tc.function.name, arguments=args))

        # Map finish_reason
        finish = choice.finish_reason
        stop_reason = {
            "stop": "end",
            "length": "max_tokens",
            "tool_calls": "tool_use",
            "function_call": "tool_use",
        }.get(finish, "other")

        usage = getattr(response, "usage", None)
        prompt_tokens = getattr(usage, "prompt_tokens", 0) or 0
        completion_tokens = getattr(usage, "completion_tokens", 0) or 0
        cached_tokens = 0
        # OpenAI exposes cached tokens via usage.prompt_tokens_details.cached_tokens
        details = getattr(usage, "prompt_tokens_details", None)
        if details is not None:
            cached_tokens = getattr(details, "cached_tokens", 0) or 0

        return ProviderResponse(
            text=text,
            tool_calls=tool_calls,
            stop_reason=stop_reason,  # type: ignore[arg-type]
            input_tokens=prompt_tokens,
            output_tokens=completion_tokens,
            cached_tokens=cached_tokens,
            raw=response,
        )

    @staticmethod
    def _build_messages(system: str, messages: list[Turn]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        if system:
            out.append({"role": "system", "content": system})

        for turn in messages:
            if isinstance(turn.content, str):
                out.append({"role": turn.role, "content": turn.content})
                continue

            # Block list — split into assistant text/tool_use and tool results
            text_parts: list[str] = []
            assistant_tool_calls: list[dict[str, Any]] = []
            tool_result_messages: list[dict[str, Any]] = []
            for b in turn.content:
                if b.type == "text":
                    text_parts.append(b.text or "")
                elif b.type == "tool_use":
                    assistant_tool_calls.append({
                        "id": b.id,
                        "type": "function",
                        "function": {
                            "name": b.name,
                            "arguments": json.dumps(b.input or {}),
                        },
                    })
                elif b.type == "tool_result":
                    tool_result_messages.append({
                        "role": "tool",
                        "tool_call_id": b.tool_use_id,
                        "content": b.content or "",
                    })

            if turn.role == "assistant":
                msg: dict[str, Any] = {"role": "assistant"}
                msg["content"] = "".join(text_parts) if text_parts else None
                if assistant_tool_calls:
                    msg["tool_calls"] = assistant_tool_calls
                out.append(msg)
            else:
                if text_parts:
                    out.append({"role": "user", "content": "".join(text_parts)})

            # Tool results follow as their own "tool" role messages
            out.extend(tool_result_messages)

        return out


_: LLMProvider = OpenAIProvider.__new__(OpenAIProvider)  # noqa: E305
