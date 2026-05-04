"""Sample agents — reference implementations the examples evaluate.

Each agent here is a function/class that takes a `Task` and returns a
`Transcript`. They're intentionally small so you can read them top-to-bottom.

- `chat_agent.ChatAgent` — single-turn Anthropic call
- `tool_using_agent.ToolUsingAgent` — tool-use loop with mock tools
- `research_agent.ResearchAgent` — search + synthesize over a tiny doc set
- `coding_agent.CodingAgent` — write Python that passes provided unit tests
"""

from agent_evals.agents.chat_agent import ChatAgent
from agent_evals.agents.tool_using_agent import ToolUsingAgent
from agent_evals.agents.research_agent import ResearchAgent
from agent_evals.agents.coding_agent import CodingAgent

__all__ = ["ChatAgent", "ToolUsingAgent", "ResearchAgent", "CodingAgent"]
