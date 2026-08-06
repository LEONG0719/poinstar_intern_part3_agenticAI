from langgraph.graph import END, StateGraph

from agent import AgentState, route_after_response, tool_node
from agent.nodes import (
    blocked_input_node,
    classify_email_node,
    decision_router_node,
    detect_risk,
    escalation_node,
    generate_response_node,
    input_guardrail_node,
    input_guardrail_router,
    memory_node,
    output_guardrail_node,
    retrieval_node,
)


graph_builder = StateGraph(AgentState)

graph_builder.add_node("memory", memory_node)
graph_builder.add_node("input_guardrail", input_guardrail_node)
graph_builder.add_node("blocked_input", blocked_input_node)
graph_builder.add_node("understanding", classify_email_node)
graph_builder.add_node("risk_detector", detect_risk)
graph_builder.add_node("retrieval", retrieval_node)
graph_builder.add_node("escalation", escalation_node)
graph_builder.add_node("response_generator", generate_response_node)
graph_builder.add_node("output_guardrail", output_guardrail_node)
graph_builder.add_node("tool", tool_node)

graph_builder.set_entry_point("memory")

graph_builder.add_conditional_edges(
    "input_guardrail",
    input_guardrail_router,
    {
        "continue": "understanding",
        "block": "blocked_input",
    },
)

graph_builder.add_conditional_edges(
    "risk_detector",
    decision_router_node,
    {
        "escalate": "escalation",
        "retrieve": "retrieval",
    },
)

graph_builder.add_conditional_edges(
    "response_generator",
    route_after_response,
    {
        "tool": "tool",
        "guardrail": "output_guardrail",
    },
)

graph_builder.add_edge("memory", "input_guardrail")
graph_builder.add_edge("understanding", "risk_detector")
graph_builder.add_edge("retrieval", "response_generator")
graph_builder.add_edge("tool", "response_generator")
graph_builder.add_edge("output_guardrail", END)
graph_builder.add_edge("blocked_input", END)
graph_builder.add_edge("escalation", END)

agent = graph_builder.compile()
