def decision_router_node(state):


    risk = state["risk_level"]


    print("Current risk:", risk)


    if "critical" in risk.lower():

        return "escalate"


    return "retrieve"