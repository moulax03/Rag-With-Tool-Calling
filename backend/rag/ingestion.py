import uuid
from backend.rag.loader import DocumentLoader
from backend.rag.chunking import TextChunker
from backend.database.chroma_client import get_collection

class IngestionPipeline:

    def __init__(self):
        self.loader = DocumentLoader()
        self.chunker = TextChunker()
        self.collection = get_collection("documents")

    def ingest_files(self, file_paths: list):

        all_chunks = []
        all_ids = []
        all_metadatas = []

        for file_path in file_paths:

            print("📄 Processing:", file_path)

            # ✅ Load text safely
            try:
                text = self.loader.load(file_path)
            except Exception as e:
                print("❌ Loader error:", e)
                continue

            # ✅ Skip empty
            if not text:
                print("⚠️ Empty file:", file_path)
                continue

            # ✅ Chunk text
            chunks = self.chunker.chunk(text)

            for i, chunk in enumerate(chunks):

                if not chunk.strip():
                    continue

                chunk_id = str(uuid.uuid4())

                all_chunks.append(chunk)
                all_ids.append(chunk_id)

                all_metadatas.append({
                    "source": file_path,
                    "chunk_index": i
                })

        # ✅ Insert into DB
        if all_chunks:
            self.collection.add(
                documents=all_chunks,
                ids=all_ids,
                metadatas=all_metadatas
            )

        return {
            "chunks": len(all_chunks)
        }