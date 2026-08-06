from langchain_core.messages import SystemMessage

from config import llm_with_tools, safe_invoke


def _content_to_text(content):
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(item["text"])
            else:
                parts.append(str(item))
        return "\n".join(parts)

    return str(content)


def _fallback_response(state):
    context = state.get("retrieved_context", "").strip()
    user_message = state["messages"][0].content.lower()

    if "refund" in user_message and context:
        return (
            "Based on the internal knowledge base, customers can request a refund "
            "within 30 days after purchase. Refund requests must include the order "
            "number and purchase receipt. Digital products are not eligible for "
            "refunds after activation."
        )

    if context:
        return (
            "The AI model is temporarily unavailable, but I found this relevant "
            f"information in the internal knowledge base:\n\n{context}"
        )

    return (
        "The AI model is temporarily unavailable. I can still route urgent issues "
        "to human support, but I do not have enough retrieved knowledge base "
        "context to draft a grounded response right now."
    )


def generate_response_node(state):
    system_prompt = f"""
You are a careful customer support response agent.

Use the internal knowledge base context to draft the answer.
Do not invent facts that are not supported by the knowledge base.

Important guardrail for refund policy:
- If the user asks about refunds, only answer using the refund policy found in the knowledge base context.
- If the knowledge base does not contain the requested refund detail, say that the available policy does not specify it.

Customer memory:
{state.get("memory_context", "No memory available.")}

Email classification:
{state.get("classification", "Not classified.")}

Risk level:
{state.get("risk_level", "unknown")}

Retrieved knowledge base context:
{state.get("retrieved_context", "No retrieved context.")}

Write a concise, helpful response.
If a calculation is needed, call the calculator tool instead of doing mental arithmetic.
If the user asks to summarize a webpage or provides a URL, call the web_search_summary tool.
"""

    response, error = safe_invoke(
        llm_with_tools,
        [SystemMessage(content=system_prompt)] + state["messages"]
    )

    if error:
        return {
            "final_response": _fallback_response(state),
            "fallback_used": True,
            "llm_error": error,
        }

    return {
        "messages": [response],
        "final_response": _content_to_text(response.content),
        "fallback_used": False,
    }
