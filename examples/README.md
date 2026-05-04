# Examples

Thirteen runnable scripts that build from a 30-line "hello eval" up to a multi-provider comparison and a fully-local Ollama setup. Read them in order — each adds one new concept.

| # | File | Teaches | Needs LLM? |
|---|---|---|---|
| 01 | [`01_hello_eval.py`](01_hello_eval.py) | The smallest possible end-to-end eval | ✅ any provider |
| 02 | [`02_string_graders.py`](02_string_graders.py) | ExactMatch, RegexMatch, FuzzyMatch, Contains* | ❌ no |
| 03 | [`03_llm_judge_basic.py`](03_llm_judge_basic.py) | Rubric-based LLM judging | ✅ any provider |
| 04 | [`04_llm_judge_with_caching.py`](04_llm_judge_with_caching.py) | Prompt caching savings (best on Anthropic) | ✅ any provider |
| 05 | [`05_capability_vs_regression.py`](05_capability_vs_regression.py) | Two suites, one codebase, opposite goals | ❌ no |
| 06 | [`06_multi_turn_support_agent.py`](06_multi_turn_support_agent.py) | User-simulator pattern + tool-call grading | ✅ tool-capable |
| 07 | [`07_research_agent_eval.py`](07_research_agent_eval.py) | Groundedness + coverage on a tiny corpus | ✅ tool-capable |
| 08 | [`08_coding_agent_eval.py`](08_coding_agent_eval.py) | Run-the-tests-as-grader pattern | ✅ any provider |
| 09 | [`09_pass_at_k_demo.py`](09_pass_at_k_demo.py) | `pass@k` vs `pass^k` on a stochastic task | ❌ no |
| 10 | [`10_calibrating_judge_to_human.py`](10_calibrating_judge_to_human.py) | Inter-annotator agreement / Cohen's kappa | ❌ no |
| 11 | [`11_full_suite_with_report.py`](11_full_suite_with_report.py) | End-to-end run + standalone HTML report | ✅ any provider |
| 12 | [`12_multi_provider_compare.py`](12_multi_provider_compare.py) | Same eval, three providers, side-by-side | ✅ at least one |
| 13 | [`13_ollama_local.py`](13_ollama_local.py) | Fully local — no API key, no cost, no internet | ✅ Ollama only |

## Running

```bash
# 1. Install with whichever provider extras you want
cd ..
pip install -e "toolkit[anthropic]"      # for Claude
pip install -e "toolkit[openai]"         # for OpenAI / Ollama
pip install -e "toolkit[all]"            # both SDKs

# 2. Set ONE of these (or skip and use Ollama)
export ANTHROPIC_API_KEY=sk-ant-...
# export OPENAI_API_KEY=sk-...
# OR install Ollama from https://ollama.com and `ollama pull llama3.2`

# 3. Run anything
python examples/01_hello_eval.py
python examples/12_multi_provider_compare.py    # same eval, every provider you have
```

Examples 02, 05, 09, and 10 use a fake agent so you can run them with **no API key** — handy for understanding the harness shape before paying for tokens.

## Switching providers

Examples 01-11 use `get_provider()` which auto-detects from your environment in this order: `AGENT_EVALS_PROVIDER` → `ANTHROPIC_API_KEY` → `OPENAI_API_KEY` → fall back to local Ollama. Override on the command line:

```bash
AGENT_EVALS_PROVIDER=openai python examples/03_llm_judge_basic.py
AGENT_EVALS_PROVIDER=ollama python examples/03_llm_judge_basic.py
```

Full provider docs: [`learn/12-providers-and-keys.md`](../learn/12-providers-and-keys.md).
