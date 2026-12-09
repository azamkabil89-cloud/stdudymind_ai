from io import BytesIO
import csv
from pypdf import PdfReader
from docx import Document

def extract_upload(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()
    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx"):
        doc = Document(BytesIO(raw))
        return "\n".join(p.text for p in doc.paragraphs)
    if name.endswith((".txt", ".md")):
        return raw.decode("utf-8", errors="replace")
    if name.endswith(".csv"):
        text = raw.decode("utf-8", errors="replace")
        return "\n".join(",".join(row) for row in csv.reader(text.splitlines()))
    raise ValueError("Unsupported file type.")

def split_text(text: str, chunk_size: int = 1100, overlap: int = 180):
    text = " ".join(text.split())
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
