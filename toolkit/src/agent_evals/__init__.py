"""agent_evals — a small, transparent toolkit for evaluating AI agents.

Public surface (what you'll import in 95% of cases):

    from agent_evals import Task, TaskSet, EvalHarness
    from agent_evals.graders import ExactMatch, RegexMatch, FuzzyMatch, LLMJudge, ToolCallCheck, Composite
    from agent_evals.metrics import pass_at_k, pass_pow_k
    from agent_evals.providers import get_provider          # bring your own key

    # auto-detect provider from env (Anthropic > OpenAI > Ollama):
    from agent_evals.providers import get_provider
    provider = get_provider()

    # explicit:
    provider = get_provider("openai", model="gpt-4o-mini")
    provider = get_provider("ollama", model="llama3.2")

Everything else is exported for advanced extension. Read the source — every
file is intentionally short.
"""

from agent_evals.tasks import Task, TaskSet, Trial, Transcript
from agent_evals.harness import EvalHarness, RunResult
from agent_evals.graders.base import Grader, GradeResult
from agent_evals.providers import LLMProvider, get_provider

__all__ = [
    "Task",
    "TaskSet",
    "Trial",
    "Transcript",
    "EvalHarness",
    "RunResult",
    "Grader",
    "GradeResult",
    "LLMProvider",
    "get_provider",
]

__version__ = "0.2.0"
