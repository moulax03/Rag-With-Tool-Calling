from datetime import datetime

def datetime_tool(input_str: str = "") -> str:
    return f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"