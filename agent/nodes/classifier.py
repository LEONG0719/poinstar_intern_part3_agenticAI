import json

from config import llm, safe_invoke


def _fallback_classification(message):
    text = message.lower()

    if any(word in text for word in ["refund", "billing", "payment", "invoice"]):
        category = "Billing"
    elif any(word in text for word in ["bug", "error", "login", "outage", "data loss", "security breach", "hacked"]):
        category = "Technical"
    elif any(word in text for word in ["feedback", "suggestion", "feature"]):
        category = "Feedback"
    else:
        category = "General"

    urgency = "High" if any(word in text for word in ["urgent", "outage", "data loss", "security breach", "hacked"]) else "Medium"
    sentiment = "Negative" if any(word in text for word in ["angry", "frustrated", "bad", "cannot", "can't", "hacked"]) else "Neutral"

    return json.dumps(
        {
            "category": category,
            "urgency": urgency,
            "sentiment": sentiment,
            "source": "rule_based_fallback",
        }
    )


def classify_email_node(state):

    message = state["messages"][-1].content


    prompt = f"""
You are a customer support classifier.

Analyze this email:

{message}


Return JSON:

{{
"category":"",
"urgency":"",
"sentiment":""
}}

"""


    response, error = safe_invoke(llm, prompt)

    if error:
        return {
            "classification": _fallback_classification(message),
            "fallback_used": True,
            "llm_error": error,
        }


    return {
        "classification": response.content,
        "fallback_used": False,
    }
