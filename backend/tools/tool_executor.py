from backend.tools.registry import TOOLS

class ToolExecutor:

    def execute(self, tool_name: str, tool_input: str):

        print(f"🔧 TOOL CALLED: {tool_name}")
        print(f"📥 INPUT: {tool_input}")

        tool = TOOLS.get(tool_name)

        if not tool:
            return f"Tool '{tool_name}' not found"

        try:
            result = tool(tool_input)
            print(f"✅ OUTPUT: {result}")
            return result

        except Exception as e:
            print(f"❌ TOOL ERROR: {str(e)}")
            return f"Tool execution failed: {str(e)}"