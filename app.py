import os
from uuid import uuid4

from agent.graph import agent
from langchain_core.messages import HumanMessage


env_customer_id = os.getenv("CUSTOMER_ID")
customer_id = env_customer_id or input(
    "Enter customer id (press Enter for new demo customer): "
).strip()

if not customer_id:
    customer_id = f"demo_{uuid4().hex[:8]}"

print(f"Using customer_id: {customer_id}")

message = input("Enter customer email/question: ").strip()

if not message:
    raise SystemExit("No input provided.")

result = agent.invoke(
    {
        "customer_id": customer_id,
        "messages":[
            HumanMessage(
                content=message
            )
        ]
    }
)


print("\n================ FINAL RESPONSE ================\n")
print(result.get("final_response"))

print("\n================ STATE SUMMARY ================\n")
print("customer_name:", result.get("customer_name"))
print("contact_count_7d:", result.get("contact_count_7d"))
print("classification:", result.get("classification"))
print("risk_level:", result.get("risk_level"))
print("risk_reason:", result.get("risk_reason"))
print("input_guardrail_passed:", result.get("input_guardrail_passed"))
print("input_guardrail_reason:", result.get("input_guardrail_reason"))
print("guardrail_passed:", result.get("guardrail_passed"))
print("guardrail_notes:", result.get("guardrail_notes"))
print("escalation_ticket:", result.get("escalation_ticket"))
print("fallback_used:", result.get("fallback_used"))
print("llm_error:", result.get("llm_error"))
