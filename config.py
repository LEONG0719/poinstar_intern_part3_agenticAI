import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from agent.tools_registry import TOOLS

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model = "gemini-3.5-flash-lite",
    temperature = 0,
    google_api_key = os.getenv("GEMINI_API_KEY_1")
)


llm_with_tools = llm.bind_tools(
    TOOLS
)


def safe_invoke(model, input_data):
    try:
        if os.getenv("FORCE_LLM_ERROR") == "1":
            raise RuntimeError("Forced LLM error for fallback testing")
        return model.invoke(input_data), None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"
