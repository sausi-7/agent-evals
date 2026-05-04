"""Provider tests using a fake provider — no API key needed.

Verifies the LLMProvider protocol, the agent loop is provider-agnostic,
and the auto-detection logic in get_provider().
"""

from __future__ import annotations

import os
from contextlib import contextmanager

import pytest

from agent_evals.agents import ChatAgent
from agent_evals.providers import (
    ContentBlock,
    LLMProvider,
    NormalizedToolCall,
    ProviderResponse,
    ToolSpec,
    Turn,
    get_provider,
)
from agent_evals.tasks import Task


@contextmanager
def env(**kwargs):
    """Temporarily set/unset env vars; restore on exit."""
    original = {k: os.environ.get(k) for k in kwargs}
    try:
        for k, v in kwargs.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        yield
    finally:
        for k, v in original.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


# --- Fake provider --------------------------------------------------------------

class FakeProvider:
    """A provider that returns canned responses, useful for tests."""

    name = "fake"
    model = "fake-1"

    def __init__(self, responses: list[ProviderResponse] | None = None):
        self.responses = responses or [ProviderResponse(text="hi", stop_reason="end")]
        self.calls: list[dict] = []

    def complete(self, system, messages, *, tools=None, max_tokens=1024,
                 temperature=None, cache_system=False):
        self.calls.append({
            "system": system, "messages": messages, "tools": tools,
            "max_tokens": max_tokens, "cache_system": cache_system,
        })
        if not self.responses:
            return ProviderResponse(text="", stop_reason="end")
        return self.responses.pop(0)


def test_fake_satisfies_protocol():
    p = FakeProvider()
    assert isinstance(p, LLMProvider)


def test_chat_agent_uses_provider():
    p = FakeProvider([ProviderResponse(text="Paris", input_tokens=10, output_tokens=2)])
    agent = ChatAgent(provider=p, system="You are a geography expert.")
    transcript = agent(Task(id="t", prompt="Capital of France?"))
    assert transcript.final_output == "Paris"
    assert transcript.input_tokens == 10
    assert transcript.output_tokens == 2
    assert len(p.calls) == 1
    assert p.calls[0]["system"] == "You are a geography expert."
    assert p.calls[0]["messages"][0].content == "Capital of France?"


def test_chat_agent_records_latency():
    p = FakeProvider()
    agent = ChatAgent(provider=p)
    transcript = agent(Task(id="t", prompt="?"))
    assert transcript.latency_ms is not None
    assert transcript.latency_ms >= 0


def test_chat_agent_records_cached_tokens():
    p = FakeProvider([ProviderResponse(text="ok", input_tokens=100, cached_tokens=80, output_tokens=2)])
    agent = ChatAgent(provider=p)
    transcript = agent(Task(id="t", prompt="?"))
    assert transcript.cached_tokens == 80


# --- get_provider auto-detection ------------------------------------------------

def test_auto_detect_anthropic_first():
    with env(ANTHROPIC_API_KEY="sk-test", OPENAI_API_KEY="sk-oai", AGENT_EVALS_PROVIDER=None):
        # We don't actually instantiate (would need anthropic SDK); we check the routing.
        # Patch the import path to avoid network/init.
        import agent_evals.providers.factory as f
        captured = {}
        def fake_anthropic(**kw):
            captured["kw"] = kw
            return "ANTHROPIC"
        # Monkeypatch: replace the dynamic import with a no-op
        from agent_evals.providers import anthropic_provider as ap
        original = ap.AnthropicProvider
        ap.AnthropicProvider = fake_anthropic  # type: ignore[assignment]
        try:
            result = f.get_provider()
            assert result == "ANTHROPIC"
        finally:
            ap.AnthropicProvider = original


def test_auto_detect_openai_when_no_anthropic():
    with env(ANTHROPIC_API_KEY=None, OPENAI_API_KEY="sk-oai", AGENT_EVALS_PROVIDER=None):
        import agent_evals.providers.factory as f
        from agent_evals.providers import openai_provider as op
        original = op.OpenAIProvider
        op.OpenAIProvider = lambda **kw: "OPENAI"  # type: ignore[assignment]
        try:
            result = f.get_provider()
            assert result == "OPENAI"
        finally:
            op.OpenAIProvider = original


def test_auto_detect_ollama_fallback():
    with env(ANTHROPIC_API_KEY=None, OPENAI_API_KEY=None, AGENT_EVALS_PROVIDER=None):
        import agent_evals.providers.factory as f
        from agent_evals.providers import ollama_provider as olp
        original = olp.OllamaProvider
        olp.OllamaProvider = lambda **kw: "OLLAMA"  # type: ignore[assignment]
        try:
            result = f.get_provider()
            assert result == "OLLAMA"
        finally:
            olp.OllamaProvider = original


def test_explicit_name_overrides_env():
    with env(ANTHROPIC_API_KEY="sk-test"):
        import agent_evals.providers.factory as f
        from agent_evals.providers import openai_provider as op
        original = op.OpenAIProvider
        op.OpenAIProvider = lambda **kw: "OPENAI-FORCED"  # type: ignore[assignment]
        try:
            result = f.get_provider("openai")
            assert result == "OPENAI-FORCED"
        finally:
            op.OpenAIProvider = original


def test_unknown_provider_raises():
    with pytest.raises(ValueError, match="unknown provider"):
        get_provider("gemini")


# --- Normalized message construction --------------------------------------------

def test_turn_text_content():
    t = Turn(role="user", content="Hello")
    assert t.role == "user"
    assert t.content == "Hello"


def test_turn_block_content():
    blocks = [
        ContentBlock(type="text", text="thinking..."),
        ContentBlock(type="tool_use", id="abc", name="search", input={"q": "paris"}),
    ]
    t = Turn(role="assistant", content=blocks)
    assert isinstance(t.content, list)
    assert t.content[1].name == "search"


def test_provider_response_defaults():
    r = ProviderResponse()
    assert r.text == ""
    assert r.tool_calls == []
    assert r.stop_reason == "end"
    assert r.input_tokens == 0
