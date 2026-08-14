from langchain_community.llms import Ollama
from backend.config.settings import settings

def get_llm():
    return Ollama(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.MODEL_NAME,
        temperature=0.2
    )