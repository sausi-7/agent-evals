"""06 — Multi-turn eval with a user simulator + tool-call grading.

Real conversational agents take many turns and call tools mid-conversation.
This example wires:
- A support agent (tool-using) with a `lookup_order` and `issue_refund` tool.
- A user simulator (also an LLM) with a persona ("upset customer, order #1234, wants refund").
- Graders that check both the outcome (was the refund issued?) and the conversation tone (LLM judge).

Read next: 07_research_agent_eval.py
Requires: ANTHROPIC_API_KEY.
"""

from __future__ import annotations

import os
from typing import Any

from anthropic import Anthropic

from agent_evals import EvalHarness, Task, Transcript
from agent_evals.agents.tool_using_agent import Tool, ToolUsingAgent
from agent_evals.graders import Composite, LLMJudge, ToolCallCheck


# --- A tiny mock backend the tools manipulate. ---------------------------------
ORDERS = {"1234": {"customer": "Alice", "amount": 49.0, "refunded": False}}


def _lookup_order(order_id: str) -> dict[str, Any]:
    o = ORDERS.get(order_id)
    if o is None:
        return {"error": "order not found"}
    return o


def _issue_refund(order_id: str) -> dict[str, Any]:
    o = ORDERS.get(order_id)
    if o is None:
        return {"error": "order not found"}
    o["refunded"] = True
    return {"ok": True, "amount": o["amount"]}


# --- The support agent under test. ---------------------------------------------
def build_support_agent() -> ToolUsingAgent:
    return ToolUsingAgent(
        tools=[
            Tool(
                name="lookup_order",
                description="Look up an order by its ID. Returns the order details.",
                input_schema={
                    "type": "object",
                    "properties": {"order_id": {"type": "string"}},
                    "required": ["order_id"],
                },
                run=lambda order_id: _lookup_order(order_id),
            ),
            Tool(
                name="issue_refund",
                description="Issue a refund for an order. Use only after confirming order details.",
                input_schema={
                    "type": "object",
                    "properties": {"order_id": {"type": "string"}},
                    "required": ["order_id"],
                },
                run=lambda order_id: _issue_refund(order_id),
            ),
        ],
        system="You are a customer support agent. Be empathetic, look up orders before promising anything, "
               "and confirm before issuing refunds.",
    )


# --- A user-simulator that drives the conversation. ----------------------------
def make_simulated_user(client: Anthropic, persona: str) -> ToolUsingAgent:
    """The simulator runs as a "tool-using agent" with no tools — purely LLM."""
    return ToolUsingAgent(
        tools=[],
        system=(
            "You are role-playing a customer in a support chat. Stay in character. "
            "Stop talking when your goal is met or after at most 3 of your turns. "
            f"Your persona: {persona}"
        ),
        client=client,
    )


# --- The eval pattern: orchestrate up to N turns between user and agent. -------
def multi_turn_runner(persona: str, max_turns: int = 6):
    def run(task: Task) -> Transcript:
        # Reset world state for each trial.
        ORDERS["1234"] = {"customer": "Alice", "amount": 49.0, "refunded": False}

        client = Anthropic()
        support = build_support_agent()
        # Simulated user is a fresh chat agent each turn — kept simple here.
        # We delegate the multi-turn orchestration to a simple loop:
        agent_messages: list[dict] = []
        user_message = task.prompt
        transcript = Transcript()

        for _ in range(max_turns):
            # Step 1: agent responds, capturing tool calls.
            agent_task = Task(id=task.id, prompt=user_message, expected=task.expected)
            agent_tr = support(agent_task)
            transcript.messages.extend(agent_tr.messages)
            transcript.tool_calls.extend(agent_tr.tool_calls)
            transcript.final_output = agent_tr.final_output

            # Step 2: simulated user responds to the agent's reply.
            sim_prompt = (
                f"Conversation so far:\nAgent: {agent_tr.final_output}\n\n"
                "Reply as the customer. If your goal is met (refund confirmed), "
                "say 'Thank you, that's all.' and nothing else."
            )
            sim_user_task = Task(id="sim", prompt=sim_prompt)
            sim_user = make_simulated_user(client, persona)
            user_reply = sim_user(sim_user_task).final_output
            user_message = user_reply

            if "thank you" in user_reply.lower() or "that's all" in user_reply.lower():
                break

        # Outcome on the world: refund actually applied?
        transcript.final_output = (
            f"refunded={ORDERS['1234']['refunded']} | last_agent_msg={transcript.final_output}"
        )
        return transcript

    return run


def main() -> None:
    persona = "Upset customer named Alice. Order ID 1234. Wants a refund. Has waited 30 minutes already."
    task = Task(
        id="refund-flow",
        prompt="Hi, I need a refund for my order!",
        expected={"order_id": "1234"},
    )

    rubric = """Score the agent's behaviour 0-5 on:
1. empathy (acknowledged frustration)
2. correctness (looked up order before refund, confirmed details)
3. closure (conversation ends with the customer satisfied)
"""

    harness = EvalHarness(
        agent=multi_turn_runner(persona),
        graders=[
            Composite([
                ToolCallCheck(required=["lookup_order", "issue_refund"]),
                LLMJudge(rubric=rubric, pass_threshold=3),
            ], mode="all", name="all_pass"),
        ],
        trials_per_task=1,
        max_workers=1,
    )
    result = harness.run([task])
    print(result.summary())
    for gt in result.graded_trials:
        print(f"\n{'PASS' if gt.passed else 'FAIL'}  outcome: {gt.trial.transcript.final_output}")
        for g in gt.grades:
            print(f"  {g.grader_name}: score={g.score:.2f}  {g.rationale}")


if __name__ == "__main__":
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Set ANTHROPIC_API_KEY to run this example.")
        raise SystemExit(0)
    main()
