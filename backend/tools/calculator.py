import re

def calculator_tool(input_str: str) -> str:
    try:
        # ✅ clean input
        cleaned = re.sub(r"[^0-9+\-*/().]", "", input_str)

        if cleaned.strip() == "":
            return "Invalid input"

        result = eval(cleaned)

        return f"Result: {result}"

    except Exception as e:
        return f"Calculation error: {str(e)}"