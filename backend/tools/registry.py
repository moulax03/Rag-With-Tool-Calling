# =========================
# IMPORT TOOLS
# =========================
from backend.tools.calculator import calculator_tool
from backend.tools.datetime_tool import datetime_tool
from backend.tools.location_tool import location_tool
from backend.tools.places_tool import places_tool

# ✅ OPTIONAL: RAG TOOL
try:
    from backend.tools.rag_tool import rag_tool
    rag_available = True
except ImportError:
    rag_available = False


# =========================
# TOOL REGISTRY ✅ SINGLE SOURCE
# =========================
TOOLS = {
    "calculator": calculator_tool,
    "datetime": datetime_tool,
    "location": location_tool,
    "places_search": places_tool   # ✅ Geoapify tool integrated
}

# ✅ Add RAG only if available
if rag_available:
    TOOLS["rag_search"] = rag_tool


# =========================
# TOOL DESCRIPTIONS
# =========================
TOOL_DESCRIPTIONS = """
Available tools:

1. calculator
   Description: Performs mathematical calculations
   Input: mathematical expression (e.g., 25 * 5)

2. datetime
   Description: Returns current date and time
   Input: no input needed

3. location
   Description: Finds real-time location of a place
   Input: place name (e.g., Kavali, Hyderabad)

4. places_search
   Description: Finds nearby places like hostels, restaurants, hospitals
   Input: full query (e.g., "men hostel near Durgam Cheruvu")

5. rag_search
   Description: Searches uploaded documents
   Input: user query
"""
