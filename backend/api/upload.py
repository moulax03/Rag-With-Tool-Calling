import os
from fastapi import APIRouter, UploadFile, File
from typing import List
from backend.rag.ingestion import IngestionPipeline

# ✅ CREATE ROUTER (VERY IMPORTANT)
router = APIRouter()

# ✅ UPLOAD DIRECTORY
UPLOAD_DIR = "backend/storage/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ✅ INIT INGESTION PIPELINE
ingestor = IngestionPipeline()


# =========================
# ✅ MAIN UPLOAD ENDPOINT
# =========================
@router.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):

    print("📁 Upload API HIT")
    print("📁 Files received:", [file.filename for file in files])

    try:
        saved_paths = []

        # ✅ SAVE FILES
        for file in files:
            file_path = os.path.join(UPLOAD_DIR, file.filename)

            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)

            saved_paths.append(file_path)

        print("✅ Files saved:", saved_paths)

        # =========================
        # ✅ INGEST DOCUMENTS
        # =========================
        result = ingestor.ingest_files(saved_paths)

        return {
            "status": "success",
            "files_uploaded": len(saved_paths),
            "chunks_created": result.get("chunks", 0)
        }

    except Exception as e:
        print("❌ Upload Error:", str(e))

        return {
            "status": "failed",
            "error": str(e)
        }


# =========================
# ✅ TEST ENDPOINT (DEBUG)
# =========================
@router.get("/upload-test")
def upload_test():
    """
    ✅ Use this to verify router is working
    """
    return {"status": "upload route working ✅"}