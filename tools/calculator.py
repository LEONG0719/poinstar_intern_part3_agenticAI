from langchain_core.tools import tool

#this is let langchain recognise this function tool
@tool 
def calculator(expression: str):
    """
    Perform mathematical calculations.

    Input:
    A mathematical expression.
    
    Example:
    10 * 20

    Returns:
    The calculation result.
    """
    
    try:
        result = eval(expression)

        return str(result)

    except Exception:
        return "Invalid calculation"