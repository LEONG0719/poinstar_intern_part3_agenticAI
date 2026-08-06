from agent.rules import CRITICAL_KEYWORDS


def detect_risk(state):

    message = state["messages"][-1].content.lower()
    contact_count = state.get("contact_count_7d", 0)


    risk = "normal"
    reasons = []


    for keyword in CRITICAL_KEYWORDS:

        if keyword in message:
            risk = "critical"
            reasons.append(f"critical keyword: {keyword}")
            break

    if contact_count > 3:
        risk = "critical"
        reasons.append("customer contacted support more than 3 times in 7 days")


    return {
        "risk_level": risk,
        "risk_reason": "; ".join(reasons) if reasons else "no critical condition detected"
    }
