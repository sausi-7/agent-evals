# agent-evals-toolkit

A small, transparent Python toolkit for evaluating AI agents.

This is the package source. For the full project — learning material, examples, datasets, the Medium article, and audience guides — see the **[parent repository README](../README.md)**.

## Install

```bash
pip install -e .
```

## Quick example

```python
from agent_evals import Task, EvalHarness, Transcript
from agent_evals.graders import ExactMatch

def my_agent(task: Task) -> Transcript:
    # call your model here, return a Transcript
    return Transcript(final_output="42")

tasks = [Task(id="t1", prompt="2+40?", expected={"answer": "42"})]
harness = EvalHarness(agent=my_agent, graders=[ExactMatch()], trials_per_task=3)
result = harness.run(tasks)
print(result.summary())
```

## Public API

```python
from agent_evals import Task, TaskSet, Trial, Transcript, EvalHarness
from agent_evals.graders import (
    ExactMatch, RegexMatch, FuzzyMatch, ContainsAll, ContainsAny,
    JsonMatch, LLMJudge, PairwiseJudge,
    ToolCallCheck, ToolCallSequenceCheck,
    Composite, AndGrader, OrGrader, WeightedGrader,
)
from agent_evals.metrics import pass_at_k, pass_pow_k, agreement
```

Read the source in `src/agent_evals/`. Every module is intentionally short.
