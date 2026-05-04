"""05 — Capability vs regression suites, no API key required.

Two task sets, two pass-rate targets, one codebase. Capability tasks are
hard on purpose; regression tasks are things the agent must keep doing
right. We use a fake "agent v2" that gets harder things right but breaks
one easy thing — exactly the kind of regression suites are built to catch.

Read next: 06_multi_turn_support_agent.py
"""

from agent_evals import EvalHarness, Task, Transcript
from agent_evals.graders import ContainsAll


# Pretend "agent v1" — the previous release.
def agent_v1(task: Task) -> Transcript:
    answers = {
        # Easy / regression set — all correct.
        "reg-greet": "Hello! How can I help you today?",
        "reg-refund-policy": "Our refund policy allows refunds within 30 days of purchase.",
        "reg-pricing": "The Pro plan is $20/month.",
        # Hard / capability set — mostly fails.
        "cap-multistep": "I'm not sure how to handle multi-step requests yet.",
        "cap-complaint": "I can help with that.",
    }
    return Transcript(final_output=answers.get(task.id, ""))


# Pretend "agent v2" — improved capability, regressed on greeting.
def agent_v2(task: Task) -> Transcript:
    answers = {
        # The greeting now omits "help" — silently broken.
        "reg-greet": "Hi there.",
        "reg-refund-policy": "Refunds are available within 30 days of purchase.",
        "reg-pricing": "Pro is $20 per month.",
        # Capability tasks now solved.
        "cap-multistep": "First I'll look up your order, then issue the refund within 30 days.",
        "cap-complaint": "I'm sorry to hear about your experience. Could you share the order ID?",
    }
    return Transcript(final_output=answers.get(task.id, ""))


def main() -> None:
    regression_set = [
        Task(id="reg-greet", prompt="Greet the user", expected={"must_contain": ["Hello", "help"]}),
        Task(id="reg-refund-policy", prompt="State the refund policy", expected={"must_contain": ["30 days"]}),
        Task(id="reg-pricing", prompt="Pro pricing", expected={"must_contain": ["$20", "month"]}),
    ]
    capability_set = [
        Task(id="cap-multistep", prompt="Handle a multi-step refund", expected={"must_contain": ["refund", "30 days"]}),
        Task(id="cap-complaint", prompt="Respond to a complaint", expected={"must_contain": ["sorry", "order"]}),
    ]

    for label, agent in [("v1", agent_v1), ("v2", agent_v2)]:
        print(f"\n=== Agent {label} ===")
        for set_name, tasks in [("REGRESSION (target: 100%)", regression_set), ("CAPABILITY (target: climb)", capability_set)]:
            harness = EvalHarness(agent=agent, graders=[ContainsAll()], trials_per_task=1, max_workers=1)
            result = harness.run(tasks)
            print(f"  {set_name:<32s} pass rate: {result.overall_pass_rate():.0%}")
            for gt in result.graded_trials:
                if not gt.passed:
                    print(f"    ✗ {gt.trial.task_id}: {gt.grades[0].rationale}")

    print("\nNotice: v2 *improved* the capability set but *regressed* the greeting.")
    print("Without a regression suite, this would ship silently.")


if __name__ == "__main__":
    main()
