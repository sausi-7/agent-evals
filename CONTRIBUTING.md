# Contributing

Thanks for thinking about contributing — this is a learning resource, so contributions that make it easier to understand are as welcome as contributions that add functionality.

## What we want

- **Better explanations.** If a paragraph confused you, propose a clearer one.
- **More example agents and tasks.** Especially for under-served domains: legal, medical, creative writing, education.
- **Real-world grader recipes.** Patterns you've used in production that the cookbook doesn't cover.
- **Translations of the learning material.**
- **Bug fixes and harness improvements.**

## What we don't want

- Heavy framework dependencies. The toolkit is intentionally small and dependency-light.
- Vendor lock-in. The toolkit should remain swappable across LLM providers.
- Documentation that assumes prior knowledge. If you reference a concept, define it or link the glossary.

## Workflow

1. Open an issue describing the change before sending a large PR.
2. For code: keep classes single-screen, type-hint everything, write a test.
3. For docs: stick to the 5-section shape used in `learn/` (Who this is for / What you'll learn / Body / Self-check / Next stop).
4. Run `pytest toolkit/tests/` before submitting.

## Code of conduct

Be kind. Assume good intent. If someone is learning publicly, help them learn — don't dunk.
