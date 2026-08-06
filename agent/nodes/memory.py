from memory.sqlite_memory import build_memory_context, record_user_message


def memory_node(state):
    customer_id = state.get("customer_id", "demo_customer")
    message = state["messages"][-1].content

    memory_result = record_user_message(customer_id, message)

    return {
        "customer_id": customer_id,
        "customer_name": memory_result["customer_name"],
        "contact_count_7d": memory_result["contact_count_7d"],
        "memory_context": build_memory_context(customer_id),
    }
