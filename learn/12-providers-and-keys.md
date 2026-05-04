# Providers & API Keys — Bring Your Own

**Who this is for:** Anyone who wants to run the toolkit but isn't sure which model provider to use, where to put their API key, or how to switch providers cleanly.

**What you'll learn:**
- The three providers the toolkit ships with (Claude, OpenAI, Ollama)
- How to set up each one, including a fully local option
- How to swap providers without changing your eval code
- When to use which (and how to compare them honestly)

---

## 1. The 90-second setup

Pick one. The toolkit auto-detects from your environment.

| Provider | Best for | Setup |
|---|---|---|
| **Claude** (Anthropic) | Strongest tool use, native prompt caching | `pip install -e "toolkit[anthropic]"` + `export ANTHROPIC_API_KEY=…` |
| **OpenAI** | Cheap mini models, broad ecosystem | `pip install -e "toolkit[openai]"` + `export OPENAI_API_KEY=…` |
| **Ollama** | Fully local, free, private | Install [Ollama](https://ollama.com), `ollama pull llama3.2`, done |

```bash
# auto-detect — picks Anthropic if its key is set, else OpenAI, else Ollama
python examples/01_hello_eval.py

# explicit override
AGENT_EVALS_PROVIDER=openai python examples/01_hello_eval.py
AGENT_EVALS_PROVIDER=ollama python examples/01_hello_eval.py
```

That's the whole API on the user side. The rest of this doc explains why and how.

## 2. Auto-detection order

`get_provider()` with no arguments inspects the environment in this order:

1. `AGENT_EVALS_PROVIDER` env var (`anthropic` | `openai` | `ollama`) — explicit override.
2. `ANTHROPIC_API_KEY` set → Anthropic.
3. `OPENAI_API_KEY` set → OpenAI.
4. Fall back to Ollama (assumes `localhost:11434`).

This means you can change providers without changing a single line of eval code — just swap the env var.

## 3. Per-provider model defaults

| Provider | Agent default | Judge default | Override env vars |
|---|---|---|---|
| Anthropic | `claude-sonnet-4-6` | `claude-haiku-4-5-20251001` | `AGENT_EVALS_AGENT_MODEL`, `AGENT_EVALS_JUDGE_MODEL` |
| OpenAI | `gpt-4o-mini` | `gpt-4o-mini` | `AGENT_EVALS_AGENT_MODEL_OPENAI`, `AGENT_EVALS_JUDGE_MODEL` |
| Ollama | `llama3.2` | `llama3.2` | `AGENT_EVALS_AGENT_MODEL_OLLAMA`, `AGENT_EVALS_JUDGE_MODEL` |

You can also pass `model="…"` directly to any provider constructor.

## 4. Explicit usage

```python
from agent_evals.providers import get_provider, OllamaProvider, OpenAIProvider
from agent_evals.agents import ChatAgent
from agent_evals.graders import LLMJudge
from agent_evals import EvalHarness, Task

# Pick whatever you want — the rest of the code is identical.
agent_provider = get_provider("openai", model="gpt-4o-mini")
judge_provider = OllamaProvider(model="llama3.2")     # local judge to save money

agent  = ChatAgent(provider=agent_provider)
grader = LLMJudge(rubric="…", provider=judge_provider)

harness = EvalHarness(agent=agent, graders=[grader], trials_per_task=3)
harness.run([Task(id="t", prompt="…", expected={"…": "…"})])
```

## 5. Tool use across providers

The toolkit normalizes tool use behind the scenes so the agent loop is provider-agnostic. You define tools once with `Tool(name, description, input_schema, run)` and they work everywhere — provider differences are handled in `providers/<name>_provider.py`.

Caveats:

- **Anthropic**: native tool support, best-in-class.
- **OpenAI**: native, requires a tool-capable model (gpt-4o, gpt-4-turbo, etc.).
- **Ollama**: requires a tool-capable local model — `llama3.1`, `qwen2.5-coder`, `mistral-nemo`. `llama3.2` (the default) handles single-shot chat well but is unreliable for multi-step tool use.

When in doubt, run [`examples/06_multi_turn_support_agent.py`](../examples/06_multi_turn_support_agent.py) against your provider — that's the toughest tool-use eval in the repo.

## 6. Prompt caching across providers

The LLM-judge grader sends `cache_system=True` to the provider on every call. Each provider handles this differently:

| Provider | Behavior |
|---|---|
| Anthropic | Adds `cache_control: ephemeral` to the system block. ~10× cheaper input tokens on repeat calls within 5-min TTL. |
| OpenAI | No-op flag. OpenAI auto-caches stable prompt prefixes ≥1024 tokens. |
| Ollama | No-op flag. Local models don't have a per-call cache concept. |

You can confirm caching is working on Anthropic by checking `cache_read_input_tokens` in the response usage (printed by [`examples/04_llm_judge_with_caching.py`](../examples/04_llm_judge_with_caching.py)).

## 7. Cost comparison (rough order of magnitude)

For one eval run of 100 tasks × 3 trials with an LLM judge over each:

| Provider | Approx cost (Nov 2026 pricing) |
|---|---|
| Claude Haiku judge + Sonnet agent | ~$0.50 |
| GPT-4o-mini judge + GPT-4o agent | ~$0.30 |
| Ollama llama3.2 (local) | $0.00 — you pay in electricity and patience |

Numbers move every quarter. For your real workload, run [`examples/12_multi_provider_compare.py`](../examples/12_multi_provider_compare.py) to get current measurements.

## 8. When to use which

A real recommendation, not a chart:

- **Default to Claude Haiku for the judge** — it's cheap, fast, and the cache-control mechanism is well-supported.
- **Default to Claude Sonnet for the agent under test** — strongest reasoning per dollar; tool use is reliable.
- **Use OpenAI** when your team is already there, or when GPT-4o-mini's price-per-token wins for your specific shape.
- **Use Ollama** for: (a) early prototyping when you don't want to spend money, (b) sensitive data that can't leave your machine, (c) reproducibility across CI (no API drift).
- **Mix and match** — a Claude judge with an Ollama agent under test is a totally reasonable setup for "is my local model good enough?" investigations.

## 9. CI tip

Pin the provider AND the model in CI. A pass-rate change that turns out to be a model change wastes a day every time:

```yaml
# .github/workflows/evals.yml
env:
  AGENT_EVALS_PROVIDER: anthropic
  AGENT_EVALS_AGENT_MODEL: claude-sonnet-4-6
  AGENT_EVALS_JUDGE_MODEL: claude-haiku-4-5-20251001
  ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
```

## Self-check

1. Where does `get_provider()` look first when no name is passed?
2. Why does the `cache_system=True` flag mean different things on different providers?
3. When would you want a Claude judge with an Ollama agent under test?

## Next stop

- → [`examples/12_multi_provider_compare.py`](../examples/12_multi_provider_compare.py) — see the side-by-side run.
- → [`examples/13_ollama_local.py`](../examples/13_ollama_local.py) — fully local, no internet.
- → [05-for-engineers.md](05-for-engineers.md) — architecture deep-dive of the provider seam.
