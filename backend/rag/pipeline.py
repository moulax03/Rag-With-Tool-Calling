from backend.database.chroma_client import get_collection

class RAGPipeline:

    def __init__(self):
        self.collection = get_collection("documents")

    def retrieve(self, query: str, k: int = 3):

        results = self.collection.query(
        query_texts=[query],
        n_results=k
        )

        docs = results.get("documents", [])

        # ✅ Flatten here itself (best practice)
        if docs and isinstance(docs[0], list):
            docs = docs[0]

        metadata = results.get("metadatas", [])
        if metadata and isinstance(metadata[0], list):
            metadata = metadata[0]

        combined = []
        for d, m in zip(docs, metadata):
            combined.append(f"[SOURCE: {m['source']}] {d}")

        return combined