from langgraph.prebuilt import ToolNode

from tools.calculator import calculator
from tools.document_search import search_company_document
from tools.web_search import web_search_summary


TOOLS = [
    calculator,
    search_company_document,
    web_search_summary,
]

tool_node = ToolNode(TOOLS)
