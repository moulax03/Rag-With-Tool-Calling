from backend.database.chroma_client import get_collection

class MemoryManager:

    def __init__(self):
        self.collection = get_collection("memory")

    def save_memory(self, session_id: str, text: str):
        self.collection.add(
            documents=[text],
            ids=[f"{session_id}_{hash(text)}"]
        )

    def retrieve_memory(self, query: str, top_k: int = 3):
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        return results.get("documents", [])