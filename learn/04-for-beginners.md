# For Complete Beginners

**Who this is for:** You've heard about AI agents and evaluations, but you've never coded and you're not sure what any of this actually means. By the end of this doc, you'll be able to explain agent evals to someone else over coffee.

**What you'll learn:**
- What an "AI agent" actually is, in plain English
- Why testing AI is harder than testing a calculator
- The kitchen analogy that makes everything click
- The three ways to grade an AI's work
- One thing to do this week even without writing code

---

## 1. What's an AI agent?

When you ask ChatGPT a question, that's a **chatbot** — one question, one answer, done.

An **AI agent** is a chatbot that can also *do things*. It can search the web, send an email, refund your order, write code and run it, look at a screenshot and click a button. It takes multiple steps, decides what to do next based on what it sees, and aims to finish a task — not just answer a question.

> Think of a chatbot as a person on the phone giving you advice. An agent is a personal assistant who actually goes and does the thing.

## 2. Why testing AI is weird

Testing a normal piece of software is straightforward: you give it the same input twice, you get the same output twice. If `2 + 2 = 4` today, it will equal 4 tomorrow.

AI is different in three ways:

1. **Same question, different answers.** Ask an AI "Write me a poem about the sea" twice. You'll get two different poems. Both can be right.
2. **There's no single correct answer.** What makes a good poem? Reasonable people disagree. Software tests assume a right answer; AI often has a *range* of right answers.
3. **The output can be a sequence of actions, not just text.** When an agent refunds an order, the "answer" is "the right tool was called, the email was sent, the customer was treated kindly." That's three things, all with their own definitions of right.

This is why we need **evals** — they're a more flexible, fuzzier kind of test, designed for things that don't have one fixed answer.

## 3. The kitchen analogy

Imagine you've hired an AI agent as a chef. You want to know if it's good. How do you evaluate it?

**The tasting spoon (manual testing).** You give it dishes to make and you taste them. Works great for the first ten dishes. Doesn't scale to a thousand orders a night.

**The recipe checklist (deterministic eval).** You write down: "Did the chef use the right amount of salt? Did they cook it for the right time? Did they not burn the kitchen down?" These are yes/no checks. They're fast, cheap, and they don't care if you've tasted ten or ten thousand dishes. But they miss things — like whether the dish actually tastes good.

**The head chef review (LLM judge).** You hire a more experienced chef to taste the AI's food and rate it on a rubric: presentation, flavor, originality. The head chef is more flexible than a checklist, but they're not free, and they sometimes have weird preferences.

**The Michelin inspector (human evaluation).** Sometimes you bring in a top expert to give an authoritative verdict. Slow, expensive, but it's the gold standard you use to check that your head chef is grading correctly.

A good evaluation program uses **all four**, in different proportions. Recipe checklists for fast feedback during development. Head chef reviews for nuanced things. The occasional Michelin inspector to keep the head chef honest. And tasting spoons forever, because nothing beats a human in the loop catching a thing the system missed.

## 4. The two big questions every eval answers

When a team runs evals, they're asking one of two questions:

**"Can it do the new thing yet?"** — This is a **capability eval**. You give it hard tasks, watch it fail most of them, and use the failures to figure out what to improve. The point is to *climb a hill*: start at 20%, work toward 80%.

**"Did we break the old thing?"** — This is a **regression eval**. You give it tasks it used to handle correctly. If the pass rate drops, something broke. The point is to *defend a fence*: stay at 99%, alarm bells if you fall below.

Most teams need both. New AI features start as capability evals. Once they work, they graduate into regression evals so you can keep them working forever.

## 5. The honesty problem (and why it matters even to non-coders)

Here's a sneaky thing: an eval can lie to you.

- It can say "the agent failed" when actually the test was written badly.
- It can say "the agent passed" when the agent gave a useless answer that happened to contain the right keyword.
- It can say "we improved" when really the test got easier.

This is why every team that takes evals seriously **reads the transcripts** — the full record of what the AI said and did. Skipping this step is like trusting your fitness tracker without ever looking at the actual workouts. The number says you're getting fitter; reality may differ.

If you're a PM, founder, or stakeholder and not a coder, the most valuable thing you can do is **ask to see the transcripts** of failed evals. Not the percentage. The actual conversations. You'll learn more in 30 minutes than from any dashboard.

## 6. One thing to do this week

You don't need to write code to start.

1. Open a doc.
2. Write down the **20 most important things** your AI product (or the AI products you use) should be able to do.
3. For each one, write down: "How would I know if it did this right?"

That document is the seed of every eval suite that has ever existed. The hardest part of evals is not the code — it's deciding what "right" means. You just did the hardest part.

## Self-check

1. What's the difference between a chatbot and an agent?
2. Why would you use a "head chef review" instead of a "recipe checklist"?
3. What do you ask to see when an eval result looks suspicious?

## Next stop

- Want vocabulary? → [glossary.md](glossary.md)
- Are you a PM and want practical templates? → [02-for-product-managers.md](02-for-product-managers.md)
- Ready to actually run something (with help)? → [01-fundamentals.md](01-fundamentals.md) then [`examples/01_hello_eval.py`](../examples/01_hello_eval.py)
