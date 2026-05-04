"""A tiny research agent that searches an in-memory document corpus.

The whole point of this agent is to be evaluable end-to-end without
network calls. The "search" tool returns top-k snippets from a small
corpus you provide. Real research agents would hit a search API; the
shape of the eval doesn't change.
"""

from __future__ import annotations

from typing import Any

from agent_evals.agents.tool_using_agent import Tool, ToolUsingAgent

RESEARCH_SYSTEM = """You are a research assistant. Use the `search` tool to look up
information in the document corpus, then synthesize a concise answer that cites
the document IDs you used in square brackets like [doc-3]. If the corpus does
not contain the answer, say so — don't make things up."""


class _Corpus:
    def __init__(self, docs: dict[str, str]):
        self.docs = docs

    def search(self, query: str, k: int = 3) -> list[dict[str, str]]:
        """Tiny BM25-free search: rank by overlap of lowercased word sets."""
        query_terms = set(query.lower().split())
        scored = []
        for doc_id, text in self.docs.items():
            terms = set(text.lower().split())
            score = len(query_terms & terms)
            if score > 0:
                scored.append((score, doc_id, text))
        scored.sort(reverse=True)
        return [{"id": doc_id, "snippet": text[:300]} for _, doc_id, text in scored[:k]]


def ResearchAgent(corpus: dict[str, str], **kwargs: Any) -> ToolUsingAgent:  # noqa: N802 — factory feels like a class
    """Factory that returns a tool-using agent wired to a search tool over `corpus`.

    `corpus` is a dict of `{doc_id: text}`. Real systems would use a vector
    database; the eval pattern is identical.
    """
    box = _Corpus(corpus)

    search_tool = Tool(
        name="search",
        description="Search the corpus for documents relevant to the query. Returns up to k snippets.",
        input_schema={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "k": {"type": "integer", "default": 3, "description": "Max number of results"},
            },
            "required": ["query"],
        },
        run=lambda query, k=3: box.search(query, k),
    )

    return ToolUsingAgent(
        tools=[search_tool],
        system=kwargs.pop("system", RESEARCH_SYSTEM),
        **kwargs,
    )
