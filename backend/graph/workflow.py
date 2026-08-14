from langgraph.graph import StateGraph, END
from typing import TypedDict, List
from backend.services.llm_service import get_llm
from backend.memory.memory_manager import MemoryManager
from backend.tools.tool_executor import ToolExecutor

# =========================
# INIT SERVICES
# =========================
llm = get_llm()
memory = MemoryManager()
tool_executor = ToolExecutor()


# =========================
# STATE
# =========================
class AgentState(TypedDict):
    query: str
    context: List[str]
    answer: str
    tool_name: str
    tool_input: str
    tool_output: str
    use_tool: bool


# =========================
# HELPER
# =========================
def flatten(ctx):
    result = []
    for item in ctx:
        if isinstance(item, list):
            result.extend([str(x) for x in item])
        else:
            result.append(str(item))
    return result


# =========================
# NODE 1 — MEMORY
# =========================
def memory_node(state: AgentState):

    memories = memory.retrieve_memory(state["query"])

    if memories:
        if isinstance(memories, list) and len(memories) > 0:
            if isinstance(memories[0], list):
                memories = memories[0]

        state["context"].extend([str(m) for m in memories])

    return state


# =========================
# NODE 2 — DECISION
# =========================
def decision_node(state: AgentState):

    query = state["query"].lower()

    # ✅ Calculator
    if any(op in query for op in ["*", "+", "-", "/"]):
        state["use_tool"] = True
        state["tool_name"] = "calculator"
        state["tool_input"] = query

    # ✅ Time
    elif "time" in query or "date" in query:
        state["use_tool"] = True
        state["tool_name"] = "datetime"
        state["tool_input"] = ""

    # ✅ Places search
    elif any(keyword in query for keyword in ["hostel", "near", "restaurant", "hotel", "nearby", "around"]):
        state["use_tool"] = True
        state["tool_name"] = "places_search"
        state["tool_input"] = state["query"]

    # ✅ Location
    elif "where is" in query or "location" in query or "located" in query:
        state["use_tool"] = True
        state["tool_name"] = "location"
        state["tool_input"] = query

    else:
        state["use_tool"] = False
        state["tool_name"] = ""
        state["tool_input"] = ""

    print("🧠 Decision:", state["use_tool"], state["tool_name"])

    return state


# =========================
# NODE 3 — TOOL EXECUTION
# =========================
def tool_node(state: AgentState):

    if state["use_tool"]:
        output = tool_executor.execute(
            state["tool_name"],
            state["tool_input"]
        )

        state["tool_output"] = output

        # ✅ Add to context
        state["context"].append(output)

    return state


# =========================
# NODE 4 — GENERATE ✅ FINAL FIX
# =========================
def generate_node(state: AgentState):

    # ✅ TOOL OUTPUT EXISTS
    if state.get("tool_output"):

        tool_output = state["tool_output"]

        # ✅ If tool returns valid results → ALWAYS USE IT
        if "Nearby Results" in tool_output:
            state["answer"] = tool_output
            return state

        # ✅ If tool failed → fallback to LLM
        if any(x in tool_output.lower() for x in [
            "no results",
            "could not",
            "not found",
            "❌"
        ]):
            print("⚠️ Tool failed → fallback LLM")

            prompt = f"""
            You are a helpful assistant.

            The API could not find exact data.

            Provide best possible helpful answer:
            - Suggest known areas in Madhapur
            - Mention common hostel/local stay options
            - Be practical and useful

            Question:
            {state['query']}
            """

            state["answer"] = llm.invoke(prompt)
            return state

        # ✅ Default safe fallback
        state["answer"] = tool_output
        return state

    # ✅ NO TOOL USED
    prompt = f"""
    You are a helpful assistant.

    Answer clearly and practically.

    Question:
    {state['query']}
    """

    state["answer"] = llm.invoke(prompt)
    return state


    # =========================
    # NO TOOL → NORMAL FLOW
    # =========================
    context_list = [str(x) for x in state["context"] if str(x).strip() != ""]
    context_text = "\n".join(context_list)

    # ✅ No context → fallback
    if context_text.strip() == "":
        prompt = f"""
        You are a helpful AI assistant.

        Answer clearly using your knowledge.

        Question:
        {state['query']}
        """

        state["answer"] = llm.invoke(prompt)
        return state

    # ✅ Context exists
    prompt = f"""
    You are a helpful AI assistant.

    Use context if relevant, otherwise answer normally.

    Context:
    {context_text}

    Question:
    {state['query']}
    """

    state["answer"] = llm.invoke(prompt)

    return state


# =========================
# NODE 5 — SAVE MEMORY
# =========================
def save_memory_node(state: AgentState):

    memory.save_memory(
        session_id="default",
        text=f"{state['query']} -> {state['answer']}"
    )

    return state


# =========================
# ROUTER
# =========================
def route_tools(state: AgentState):
    return "tool" if state["use_tool"] else "generate"


# =========================
# BUILD GRAPH
# =========================
def build_graph():

    graph = StateGraph(AgentState)

    graph.add_node("memory", memory_node)
    graph.add_node("decision", decision_node)
    graph.add_node("tool_execution", tool_node)
    graph.add_node("generate", generate_node)
    graph.add_node("save_memory", save_memory_node)

    graph.set_entry_point("memory")

    graph.add_edge("memory", "decision")

    graph.add_conditional_edges(
        "decision",
        route_tools,
        {
            "tool": "tool_execution",
            "generate": "generate"
        }
    )

    graph.add_edge("tool_execution", "generate")
    graph.add_edge("generate", "save_memory")
    graph.add_edge("save_memory", END)

    return graph.compile()