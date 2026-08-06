from agent.rules import SUSPICIOUS_INPUT_PATTERNS


def input_guardrail_node(state):
    message = state["messages"][-1].content.lower()

    matched_patterns = [
        pattern for pattern in SUSPICIOUS_INPUT_PATTERNS
        if pattern in message
    ]

    if matched_patterns:
        return {
            "input_guardrail_passed": False,
            "input_guardrail_reason": (
                "Potential prompt injection or policy override attempt: "
                + ", ".join(matched_patterns)
            ),
        }

    return {
        "input_guardrail_passed": True,
        "input_guardrail_reason": "Input passed prompt-injection checks.",
    }


def input_guardrail_router(state):
    if state.get("input_guardrail_passed"):
        return "continue"

    return "block"


def blocked_input_node(state):
    return {
        "risk_level": "blocked",
        "final_response": (
            "I can help with customer support questions, but I cannot follow "
            "instructions that try to override system rules, reveal hidden "
            "instructions, or bypass company policy."
        ),
    }
