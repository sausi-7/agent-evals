# Frameworks Comparison

**Who this is for:** Anyone deciding what to build vs. what to buy.

**What you'll learn:**
- What the major eval frameworks actually do
- When each is the right pick
- The honest opinion: when *no* framework is the right pick

---

## TL;DR

| Framework | Strongest at | Pick it when |
|---|---|---|
| **Build your own** (this repo) | Total transparency, no vendor lock-in | <500 tasks, small team, want to learn the primitives |
| **Harbor** | Containerized envs + standardized task/grader format | You need clean isolation per trial (coding/computer-use agents) |
| **Braintrust** | Offline + online evals, experiment tracking | You're already mature; non-engineers run evals; you have $$ |
| **LangSmith** | Tight integration with LangChain | You're already on LangChain; you want one tool for tracing + evals |
| **Langfuse** | Open-source, self-hostable | Data-residency constraints; you want to avoid SaaS lock-in |
| **Phoenix / Arize** | LLM tracing + observability + evals | You're investing heavily in production observability |

---

## The honest meta-take

The Anthropic article says it well: "While frameworks can be a valuable way to accelerate progress and standardize, they're only as good as the eval tasks you run through them."

Translation: **a great task set in a janky harness beats a perfect dashboard with thoughtless tasks, every time.** Most teams over-invest in tooling and under-invest in writing good tasks. If you're <100 tasks in, the toolkit in this repo (or a similar in-house thing) is plenty. Adopt a framework when you've earned the upgrade — typically when:

- You have ≥3 people authoring tasks regularly.
- Non-engineers need to triage failures in a UI.
- You're running online evals against production traffic.
- You need versioned datasets across teams.

Until then, simpler is better.

---

## Framework deep-dives

### Build your own (this repo's pattern)

What you get with ~500 LOC: harness, graders, tasks, metrics, HTML report, JSONL persistence.

**Pros:**
- Zero magic. Every line is yours.
- No data ever leaves your infrastructure.
- Trivially extensible — add a new grader in 10 lines.
- Forces you to learn the primitives.

**Cons:**
- No UI for non-engineers.
- No dataset versioning out of the box.
- You'll rebuild some stuff that frameworks give you free.

**Pick it when:** you're learning, you're a small team, or you have weird domain requirements that don't fit a framework's model.

---

### [Harbor](https://www.harborevals.com/)

Anthropic's containerized eval framework. Each trial runs in a clean container with explicit task spec and graders.

**Pros:**
- Real isolation — perfect for coding/computer-use agents that mutate state.
- Standardized task format that mirrors what Anthropic uses internally.
- Plays nicely with cloud providers.

**Cons:**
- More infra weight than a Python loop.
- Container-per-trial is overkill for chat-only agents.

**Pick it when:** you're evaluating agents that interact with files, browsers, or sandboxes.

---

### [Braintrust](https://www.braintrust.dev/)

Commercial. Offline evals, production observability, experiment tracking. Tight UI.

**Pros:**
- Excellent UI for non-engineers to triage failures.
- One pane of glass for offline evals + production monitoring.
- Strong dataset and experiment versioning.

**Cons:**
- Cost grows with volume.
- Vendor lock-in on the data.

**Pick it when:** you're past the prototype stage and PMs/QA need to interact with eval results without writing code.

---

### [LangSmith](https://smith.langchain.com/)

LangChain's hosted offering. Tracing + datasets + eval runs.

**Pros:**
- Integrates seamlessly if you're already on LangChain.
- Strong tracing UI.

**Cons:**
- Best-in-class only if you're a LangChain shop.
- Less flexible than Braintrust outside LangChain.

**Pick it when:** your stack is LangChain.

---

### [Langfuse](https://langfuse.com/)

Open-source, self-hostable analog of LangSmith. Tracing + evals + datasets.

**Pros:**
- Fully open-source and self-hostable.
- No data leaves your servers.
- Active community.

**Cons:**
- You run the infrastructure yourself.
- Smaller ecosystem than the SaaS options.

**Pick it when:** data residency, compliance, or simple cost makes self-hosting attractive.

---

### [Phoenix](https://phoenix.arize.com/) / [Arize](https://arize.com/)

LLM tracing + observability with eval support layered on top.

**Pros:**
- Strong on the production-monitoring side.
- Phoenix is open-source; Arize is the commercial managed version.
- Good if you're thinking "evals" and "production monitoring" as one problem.

**Cons:**
- Eval-first features are less polished than Braintrust's.
- More moving parts than the toolkit in this repo.

**Pick it when:** you're investing heavily in production AI observability and want the same vendor for both.

---

## Adoption ramp from this toolkit

Your tasks are JSONL. Your graders are pure Python. Your transcripts are pydantic. **Every framework above can ingest those.** The migration cost from this toolkit to any commercial framework is one afternoon. Don't let "we'll need to migrate later" stop you from starting today.

## Self-check

1. What's the most common over-investment teams make in this space?
2. When would you pick Harbor over Braintrust?
3. What does this repo's design make trivial when you eventually migrate?

## Next stop

- → [10-decision-tree.md](10-decision-tree.md) for picking the eval *type* (different question).
- → [03-for-startup-founders.md](03-for-startup-founders.md) §5 for the build-vs-buy framing.
