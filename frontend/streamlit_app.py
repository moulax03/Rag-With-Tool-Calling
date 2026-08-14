import streamlit as st
import requests
import uuid
import time

# =========================
# CONFIG
# =========================
CHAT_API_URL = "http://localhost:8000/chat"
UPLOAD_API_URL = "http://localhost:8000/upload"

st.set_page_config(page_title="Enterprise AI Agent", layout="wide")

# =========================
# SESSION STATE INIT
# =========================
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = {}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = "default"

# =========================
# SIDEBAR
# =========================
st.sidebar.title("🧠 Enterprise AI Agent")

# -------- Chat Controls --------
st.sidebar.markdown("## 💬 Chats")

if st.sidebar.button("➕ New Chat"):
    new_id = str(uuid.uuid4())
    st.session_state.session_id = new_id
    st.session_state.messages = []
    st.session_state.current_chat = new_id

if st.sidebar.button("🗑 Clear Chat"):
    st.session_state.messages = []

st.sidebar.markdown("---")

# -------- Session Info --------
st.sidebar.markdown("## 🆔 Session")
st.sidebar.code(st.session_state.session_id)

# -------- Document Upload --------
st.sidebar.markdown("## 📂 Upload Documents")

uploaded_files = st.sidebar.file_uploader(
    "Upload files",
    type=["pdf", "docx", "txt", "csv"],
    accept_multiple_files=True
)

if st.sidebar.button("📥 Process Documents"):
    if uploaded_files:
        with st.spinner("Processing documents..."):

            files = [
                ("files", (file.name, file.getvalue()))
                for file in uploaded_files
            ]

            try:
                response = requests.post(UPLOAD_API_URL, files=files)

                if response.status_code == 200:
                    data = response.json()

                    if data.get("status") == "success":
                        st.sidebar.success("✅ Documents processed!")
                        st.sidebar.json(data)
                    else:
                        st.sidebar.error(f"❌ Error: {data.get('error')}")
                else:
                    st.sidebar.error(f"❌ Upload failed: {response.text}")


            except Exception:
                st.sidebar.error("🚫 Backend not reachable")

st.sidebar.markdown("---")

# -------- Memory Settings --------
st.sidebar.markdown("## 🧠 Memory Settings")

memory_enabled = st.sidebar.toggle("Enable Memory", value=True)
rag_enabled = st.sidebar.toggle("Enable RAG", value=True)

st.sidebar.markdown("---")

# -------- Agent Info --------
st.sidebar.markdown("## ⚙️ Agent Info")
st.sidebar.write("Model: **Qwen / Ollama**")
st.sidebar.write("Vector DB: **ChromaDB**")
st.sidebar.write("Framework: **LangGraph**")

st.sidebar.markdown("---")
st.sidebar.caption("Enterprise AI Agent v1.0")

# =========================
# MAIN CHAT UI
# =========================
st.title("💬 Enterprise AI Chat")

# -------- Display Chat History --------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# =========================
# USER INPUT
# =========================
user_input = st.chat_input("Ask something...")

if user_input:

    # ✅ Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # -------- API CALL --------
    payload = {
        "query": user_input,
        "session_id": st.session_state.session_id,
        "memory": memory_enabled,
        "rag": rag_enabled
    }

    # =========================
    # ASSISTANT RESPONSE
    # =========================
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        try:
            with st.spinner("🤖 Thinking..."):

                response = requests.post(CHAT_API_URL, json=payload)

                if response.status_code == 200:
                    result = response.json()

                    answer = result.get("answer", "")
                    metrics = result.get("metrics", {})

                    # ✅ STREAMING EFFECT
                    for chunk in answer.split():
                        full_response += chunk + " "
                        time.sleep(0.015)
                        message_placeholder.markdown(full_response + "▌")

                    message_placeholder.markdown(full_response)

                    # ✅ METRICS DISPLAY
                    with st.expander("📊 Response Metrics"):
                        st.write(f"✅ Groundedness: {metrics.get('groundedness', 0):.2f}")
                        st.write(f"✅ Factuality: {metrics.get('factuality', 0):.2f}")
                        st.write(f"✅ Relevance: {metrics.get('relevance', 0):.2f}")
                        st.write(f"✅ Context Usage: {metrics.get('context_usage', 0):.2f}")

                else:
                    message_placeholder.error("❌ Backend error")

        except Exception:
            message_placeholder.error("🚫 Cannot connect to backend")

    # ✅ Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response
    })
