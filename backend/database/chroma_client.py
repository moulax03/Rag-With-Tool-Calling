import chromadb
from backend.config.settings import settings

def get_chroma_client():
    return chromadb.Client(
        settings=chromadb.config.Settings(
            persist_directory=settings.CHROMA_PATH,
            anonymized_telemetry=False  # ✅ disable telemetry
        )
    )

def get_collection(name="enterprise_rag"):
    client = get_chroma_client()
    return client.get_or_create_collection(name=name)