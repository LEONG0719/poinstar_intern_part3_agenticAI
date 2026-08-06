from datetime import datetime, timezone
from uuid import uuid4


def escalation_node(state):
    ticket_id = f"ESC-{uuid4().hex[:8].upper()}"
    customer_id = state.get("customer_id", "unknown")
    message = state["messages"][-1].content
    risk_reason = state.get("risk_reason", "critical issue detected")

    if "more than 3 times" in risk_reason:
        reason_text = (
            "you have contacted support several times recently, and we want "
            "to make sure this is resolved properly"
        )
    else:
        reason_text = (
            "your message mentions a potentially critical issue that requires "
            "specialist review"
        )

    final_response = (
        f"I’m going to escalate this to a human support agent because {reason_text}. "
        f"Your ticket id is {ticket_id}."
    )

    return {
        "final_response": final_response,
        "escalation_ticket": {
            "ticket_id": ticket_id,
            "customer_id": customer_id,
            "risk_level": state.get("risk_level", "critical"),
            "risk_reason": risk_reason,
            "message": message,
            "created_at": datetime.now(timezone.utc).isoformat(),
        },
    }
