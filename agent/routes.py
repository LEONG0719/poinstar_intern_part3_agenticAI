from agent.state import AgentState


def route_after_response(state: AgentState):
    last_message = state["messages"][-1]

    if getattr(last_message, "tool_calls", None):
        return "tool"

    return "guardrail"
