import os
import pandas as pd
from pypdf import PdfReader
from docx import Document

class DocumentLoader:

    def load(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".pdf":
            return self._load_pdf(file_path)

        elif ext == ".docx":
            return self._load_docx(file_path)

        elif ext == ".txt":
            return self._load_txt(file_path)

        elif ext == ".csv":
            return self._load_csv(file_path)

        else:
            raise ValueError(f"Unsupported file type: {ext}")

    def _load_pdf(self, path):
        reader = PdfReader(path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text

    def _load_docx(self, path):
        doc = Document(path)
        return "\n".join([p.text for p in doc.paragraphs])

    def _load_txt(self, path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def _load_csv(self, path):
        df = pd.read_csv(path)
        return df.to_string()
