from fastapi import FastAPI

# ✅ Import routers
from backend.api.chat import router as chat_router
from backend.api.upload import router as upload_router   # ✅ THIS IS MISSING

app = FastAPI(title="Enterprise AI Agent")

# ✅ Include routers
app.include_router(chat_router)
app.include_router(upload_router)   # ✅ THIS FIXES YOUR ERROR


@app.get("/")
def root():
    return {"message": "✅ API is running"}