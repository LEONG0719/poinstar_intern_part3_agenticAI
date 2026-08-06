from agent.rules import REFUND_ALLOWED_FACTS, REFUND_UNSUPPORTED_TERMS


def output_guardrail_node(state):
    user_message = state["messages"][0].content.lower()
    final_response = state.get("final_response", "")

    if "refund" not in user_message:
        return {
            "guardrail_passed": True,
            "guardrail_notes": "No refund-policy claim detected.",
        }

    response_lower = final_response.lower()
    for term in REFUND_UNSUPPORTED_TERMS:
        if term in response_lower:
            safe_response = (
                "According to the internal refund policy, customers can request "
                "a refund within 30 days after purchase. Refund requests must "
                "include the order number and purchase receipt. Digital products "
                "are not eligible for refunds after activation."
            )

            return {
                "final_response": safe_response,
                "guardrail_passed": False,
                "guardrail_notes": f"Removed unsupported refund-policy claim: {term}",
            }

    missing_facts = [
        fact for fact in REFUND_ALLOWED_FACTS
        if fact not in response_lower
    ]

    return {
        "guardrail_passed": True,
        "guardrail_notes": (
            "Refund answer grounded in KB."
            if not missing_facts
            else "Refund answer did not mention every KB fact, but no unsupported claim was detected."
        ),
    }
