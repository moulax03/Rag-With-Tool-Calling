from backend.rag.pipeline import RAGPipeline

rag = RAGPipeline()

def rag_tool(query: str) -> str:
    docs = rag.retrieve(query)
    return "\n".join(docs)
