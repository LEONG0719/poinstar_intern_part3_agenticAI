from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[
        list[AnyMessage],
        add_messages,
    ]

    classification: str
    risk_level: str
    retrieved_context: str
    final_response: str
    customer_id: str
    customer_name: str
    contact_count_7d: int
    memory_context: str
    risk_reason: str
    guardrail_passed: bool
    guardrail_notes: str
    escalation_ticket: dict
    input_guardrail_passed: bool
    input_guardrail_reason: str
    fallback_used: bool
    llm_error: str
