# Glossary

One-line definitions of every term used in this repo. If a word in any other doc confused you, look here first.

---

**Agent** — A system built around an LLM that can take multiple steps, use tools, and adapt mid-task to achieve a goal. Distinct from a chatbot, which produces one response per prompt.

**Agent harness / scaffold** — The code surrounding the model that loops, parses tool calls, dispatches actions, and feeds results back. The agent's "skeleton."

**Capability eval** — An eval that targets things the agent struggles with. Pass rates start low; the point is to find a hill to climb.

**Code-based grader** — A grader implemented in plain code (string match, regex, JSON equality, running unit tests). Fast, cheap, deterministic; brittle to valid variations.

**Composite grader** — A grader built by combining other graders with AND/OR/weighted logic. Lets you say "task passes if `tool_called` AND (`output_matches` OR `judge_score >= 4`)."

**Dataset** — A set of tasks, often stored in JSONL. Also called a *task set* or *eval suite*.

**Deterministic grader** — A code-based grader that always returns the same verdict for the same trial. The opposite of an LLM judge.

**Eval / Evaluation** — A process that gives an agent a task, runs it, and grades the result against pre-defined criteria.

**Eval harness** — The code that orchestrates an eval run end-to-end: load tasks, dispatch to agent, capture transcripts, run graders, persist results.

**Eval suite** — A collection of related tasks measuring some specific capability or domain. Equivalent to a unit-test file in regular software.

**Golden dataset** — A curated, hand-vetted set of tasks with known-good answers. The "ground truth" used for regression evals.

**Grader** — A piece of logic that decides if a trial passed. Three families: code-based, model-based (LLM judge), human.

**Groundedness** — How well the agent's claims are supported by the source material. Common grader for research and RAG agents.

**Holdout set** — A portion of your tasks reserved and never shown during development. Used to verify you haven't overfit to your visible eval set.

**Inter-annotator agreement** — How often two human graders (or a human and an LLM judge) reach the same verdict. The standard way to calibrate an LLM judge.

**LLM judge** — A grader that uses another model call to score the trial. Flexible but non-deterministic and expensive.

**Multi-turn eval** — An eval where the agent and user (often a simulated one) exchange multiple messages. Used for conversational agents.

**Outcome** — The actual final state of the world after a trial — separate from what the transcript claims happened. Outcome graders verify the file got written, the refund got issued, etc.

**Pairwise comparison** — A judge pattern where instead of scoring on a rubric, you ask "is response A or response B better?" Often more reliable than absolute scoring.

**pass@k** — The probability the agent gets the task right *at least once* in k trials. Goes up with k. Right metric when one working answer suffices.

**pass^k** — The probability the agent gets the task right *every time* in k trials. Goes down with k. Right metric when consistency is required.

**Prompt caching** — An Anthropic API feature that lets you mark stable parts of a prompt (like a long rubric) as cacheable, dramatically reducing cost on repeated calls. Used in this toolkit's `llm_judge.py`.

**Rapidfuzz** — A Python library for fast fuzzy string matching. Used by the `string_match` grader for "close enough" comparisons.

**Regression eval** — An eval that targets things the agent already does correctly. Pass rates should stay near 100%; a drop means something broke.

**Rubric** — A structured scoring guide for an LLM judge. Lists the dimensions (clarity, accuracy, tone) and the criteria for each score level.

**Saturation** — When all (or nearly all) tasks in an eval suite pass. The eval has stopped giving signal — time to graduate it to regression and write harder tasks.

**Single-turn eval** — An eval where the agent gets one prompt and produces one output. Simpler than multi-turn.

**Static analysis grader** — A grader that examines code without running it (lint, types, security). Useful for coding-agent evals.

**Task** — A single test case: inputs + success criteria. The unit of an eval suite.

**Tool call verification** — A grader that inspects the transcript to check whether specific tools were called (or not called).

**Trace** — Synonym for transcript. The full record of a trial.

**Trajectory** — Synonym for transcript. Often used in research papers.

**Transcript** — The complete recording of a trial: prompts, model outputs, tool calls, tool results, intermediate reasoning. The single most important debugging artifact.

**Trial** — One attempt at a single task. Multiple trials per task account for non-determinism.

**User simulator** — A model configured to play the role of a user, used in multi-turn evals to drive realistic conversations against the agent under test.
