from fastapi import APIRouter
from backend.models.schemas import ChatRequest
from backend.agents.langgraph_agent import EnterpriseAgent

# ✅ CREATE ROUTER (THIS WAS MISSING ❗)
router = APIRouter()

# ✅ INIT AGENT
agent = EnterpriseAgent()


# =========================
# CHAT ENDPOINT
# =========================
@router.post("/chat")
async def chat(req: ChatRequest):

    try:
        result = agent.run(req.query)

        return {
            "answer": result.get("answer", "")
        }

    except Exception as e:
        print("❌ API ERROR:", str(e))

        return {
            "answer": "Something went wrong ❌"
        }
