# Agent Evals — A Toolkit & Learning Resource

> Everything you need to learn, build, and ship evaluations for AI agents — whether you're a product manager, engineer, founder, or someone who has never written a line of code. **Bring your own key**: works with Claude, OpenAI, or Ollama (local).

This repo is a complete, runnable companion to Anthropic's article ["Demystifying Evals for AI Agents"](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents). It contains:

- **A small, transparent Python toolkit** (`pip install -e toolkit/`) with a clean provider abstraction over Claude, OpenAI, and Ollama.
- **An interactive visual handbook** ([vibeengines.com/handbook/agent-evals](https://vibeengines.com/handbook/agent-evals)) with five live widgets — try graders in your browser, drag sliders to feel `pass@k` vs `pass^k`, diagnose broken evals.
- **Audience-routed learning material** — different doors for PMs, engineers, founders, beginners.
- **13 numbered example scripts** that build from "30-line hello eval" to "same suite, three providers, side-by-side."
- **Sample golden datasets** (support QA, coding tasks, research questions, ambiguity-mode teaching set).
- **A Medium-ready article** for sharing the ideas.

---

## Bring your own key

The toolkit auto-detects whichever provider you've set up. Pick one — or all three:

| Provider | Setup | Cost | Best for |
|---|---|---|---|
| **🟣 Claude** (Anthropic) | `export ANTHROPIC_API_KEY=…` | $$ | Strongest tool use, native prompt caching |
| **🟢 OpenAI** | `export OPENAI_API_KEY=…` | $ | Cheap mini models, broad ecosystem |
| **🔵 Ollama** (local) | [Install](https://ollama.com) + `ollama pull llama3.2` | free | Private, offline, no rate limits |

You change providers without changing eval code:

```bash
AGENT_EVALS_PROVIDER=anthropic python examples/01_hello_eval.py
AGENT_EVALS_PROVIDER=openai    python examples/01_hello_eval.py
AGENT_EVALS_PROVIDER=ollama    python examples/01_hello_eval.py
```

Or run all three side-by-side with one command:

```bash
python examples/12_multi_provider_compare.py
```

Full setup details in [learn/12-providers-and-keys.md](learn/12-providers-and-keys.md).

---

## Who are you?

Pick a door. Each path is self-contained — you don't have to read the others.

| You are... | Start here | Then |
|---|---|---|
| 🆕 **New to AI / no coding background** | [learn/04-for-beginners.md](learn/04-for-beginners.md) | [Visual handbook](https://vibeengines.com/handbook/agent-evals) |
| 📋 **A product manager** | [learn/02-for-product-managers.md](learn/02-for-product-managers.md) | [templates/eval-spec-template.md](templates/eval-spec-template.md) |
| 💼 **A startup founder / non-tech leader** | [learn/03-for-startup-founders.md](learn/03-for-startup-founders.md) | [learn/09-frameworks-comparison.md](learn/09-frameworks-comparison.md) |
| 🛠 **An engineer or ML practitioner** | [learn/05-for-engineers.md](learn/05-for-engineers.md) | [examples/](examples/) |
| 🤔 **Just curious / want the big picture** | [Visual handbook](https://vibeengines.com/handbook/agent-evals) | [article/medium-article.md](article/medium-article.md) |

---

## Quickstart for engineers

```bash
git clone <this-repo>
cd agent-evals

# Install with your preferred provider extras
pip install -e "toolkit[anthropic]"      # for Claude
pip install -e "toolkit[openai]"         # for OpenAI / Ollama
pip install -e "toolkit[all]"            # both SDKs

# Set ONE of these (or skip all and use Ollama)
export ANTHROPIC_API_KEY=sk-ant-...
# export OPENAI_API_KEY=sk-...

python examples/01_hello_eval.py         # smallest possible eval
agent-evals providers                    # which providers can I run?
agent-evals run datasets/support_qa.jsonl --max-tasks 5
```

---

## What's in the box

```
agent-evals/
├── learn/         # 13 markdown guides, audience-routed
├── toolkit/       # The Python package: providers, harness, graders, agents, metrics
├── examples/      # 13 numbered runnable scripts
├── datasets/      # JSONL golden datasets
└── templates/     # eval spec, task YAML, grader checklist
```

The interactive visual handbook is hosted at [vibeengines.com/handbook/agent-evals](https://vibeengines.com/handbook/agent-evals).

Read [learn/00-start-here.md](learn/00-start-here.md) for a full table of contents.

---

## Why this exists

Most agent eval material is either too abstract (blog posts with no code) or too low-level (framework docs that assume you already know what you're building). And most toolkits force you into one model vendor. This repo is the bridge: a single resource that goes from *"what is an eval?"* to *"here is a full grading harness with prompt caching, pass@k metrics, and an HTML report — running against the model and provider of your choice."*

If you find this useful, share it. If you find a gap, open an issue or PR — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
