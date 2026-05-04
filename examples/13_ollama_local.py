"""13 — A fully local eval. No API key, no cost, no data leaving your machine.

Setup (one time):

    # 1. Install Ollama from https://ollama.com
    ollama serve                   # starts the local server
    ollama pull llama3.2           # ~2GB, fits in 8GB RAM
    # for tool use:
    ollama pull llama3.1           # or qwen2.5-coder, mistral-nemo

Then just run this file. No env vars needed.

Read next: nothing — you've finished the example track.
"""

from __future__ import annotations

from agent_evals import EvalHarness, Task, TaskSet
from agent_evals.agents import ChatAgent
from agent_evals.graders import ContainsAll, LLMJudge, Composite
from agent_evals.providers import OllamaProvider


# Use the same model for both the agent under test and the LLM judge.
# In production you'd probably use a stronger model as the judge.
MODEL = "llama3.2"
RUBRIC = """Score 0-5 on:
1. correctness — answers the actual question
2. brevity — single sentence preferred for FAQ-style questions
"""


def main() -> None:
    try:
        agent_provider = OllamaProvider(model=MODEL)
        judge_provider = OllamaProvider(model=MODEL)
    except Exception as e:  # noqa: BLE001
        print(f"Could not connect to Ollama: {e}")
        print("Run `ollama serve` in another terminal, then `ollama pull {MODEL}`.")
        return

    tasks = TaskSet([
        Task(id="capital", prompt="What is the capital of France? Answer with just the city name.",
             expected={"must_contain": ["Paris"]}),
        Task(id="bool",    prompt="Is the Earth round? Yes or no.",
             expected={"must_contain": ["Yes"]}),
        Task(id="math",    prompt="What is 7 * 8?",
             expected={"must_contain": ["56"]}),
    ])

    grader = Composite([
        ContainsAll(),
        LLMJudge(rubric=RUBRIC, pass_threshold=3, provider=judge_provider),
    ], mode="all", name="local_check")

    harness = EvalHarness(
        agent=ChatAgent(provider=agent_provider, system="You are a precise, terse assistant."),
        graders=[grader],
        trials_per_task=1,
        max_workers=1,  # most laptops can't do parallel local LLMs
    )

    print(f"Running 3 tasks with {MODEL} locally (no internet, no cost)...")
    result = harness.run(tasks)

    print("\n" + result.summary())
    for gt in result.graded_trials:
        mark = "✓" if gt.passed else "✗"
        print(f"  {mark} {gt.trial.task_id}: {gt.trial.transcript.final_output[:100]!r}")


if __name__ == "__main__":
    main()
