"""A tool-using agent — provider-agnostic Anthropic-style tool loop.

Same loop as before, but it talks to any LLMProvider (Anthropic, OpenAI,
or Ollama). The provider handles message-format translation internally.
"""

from __future__ import annotations

import json
import time
from typing import Any, Callable

from agent_evals.providers import (
    ContentBlock,
    LLMProvider,
    ToolSpec,
    Turn,
    get_provider,
)
from agent_evals.tasks import Message, Task, Transcript


class Tool:
    """A python callable + an Anthropic-shaped tool spec."""

    def __init__(
        self,
        name: str,
        description: str,
        input_schema: dict[str, Any],
        run: Callable[..., Any],
    ):
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.run = run

    def to_spec(self) -> ToolSpec:
        return ToolSpec(name=self.name, description=self.description, input_schema=self.input_schema)


class ToolUsingAgent:
    def __init__(
        self,
        tools: list[Tool],
        system: str = "You are a helpful assistant. Use tools when they help. Reply concisely when finished.",
        max_tokens: int = 1024,
        max_iterations: int = 8,
        provider: LLMProvider | None = None,
    ):
        self.tools = {t.name: t for t in tools}
        self.system = system
        self.max_tokens = max_tokens
        self.max_iterations = max_iterations
        self.provider = provider or get_provider()

    def __call__(self, task: Task) -> Transcript:
        transcript = Transcript()
        transcript.append(Message(role="system", content=self.system))
        transcript.append(Message(role="user", content=task.prompt))

        conversation: list[Turn] = [Turn(role="user", content=task.prompt)]
        tool_specs = [t.to_spec() for t in self.tools.values()]
        start = time.perf_counter()
        final_text = ""

        for _ in range(self.max_iterations):
            response = self.provider.complete(
                system=self.system,
                messages=conversation,
                tools=tool_specs if tool_specs else None,
                max_tokens=self.max_tokens,
            )

            # Record assistant turn — text and any tool_use blocks
            assistant_blocks: list[ContentBlock] = []
            if response.text:
                assistant_blocks.append(ContentBlock(type="text", text=response.text))
            for tc in response.tool_calls:
                assistant_blocks.append(ContentBlock(
                    type="tool_use", id=tc.id, name=tc.name, input=tc.arguments
                ))

            if assistant_blocks:
                conversation.append(Turn(role="assistant", content=assistant_blocks))

            if response.stop_reason != "tool_use":
                final_text = response.text
                if final_text:
                    transcript.append(Message(role="assistant", content=final_text))
                break

            # Run each tool the model wanted
            tool_result_blocks: list[ContentBlock] = []
            for tc in response.tool_calls:
                tool = self.tools.get(tc.name)
                if tool is None:
                    result_text = f"ERROR: unknown tool {tc.name!r}"
                else:
                    try:
                        result = tool.run(**tc.arguments)
                        result_text = result if isinstance(result, str) else json.dumps(result, default=str)
                    except Exception as e:  # noqa: BLE001
                        result_text = f"ERROR: {type(e).__name__}: {e}"

                transcript.append(Message(
                    role="tool",
                    content=result_text,
                    tool_name=tc.name,
                    tool_input=tc.arguments,
                    tool_result=result_text,
                ))
                tool_result_blocks.append(ContentBlock(
                    type="tool_result", tool_use_id=tc.id, content=result_text
                ))

            conversation.append(Turn(role="user", content=tool_result_blocks))

        transcript.final_output = final_text
        transcript.latency_ms = (time.perf_counter() - start) * 1000
        return transcript
