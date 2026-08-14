from backend.graph.workflow import build_graph

class EnterpriseAgent:

    def __init__(self):
        self.graph = build_graph()

    def run(self, query: str):

        state = {
            "query": query,
            "context": [],
            "answer": "",
            "tool_name": "",
            "tool_input": "",
            "tool_output": "",
            "use_tool": False
        }

        result = self.graph.invoke(state)

        return {
            "answer": result.get("answer", "")
        }
