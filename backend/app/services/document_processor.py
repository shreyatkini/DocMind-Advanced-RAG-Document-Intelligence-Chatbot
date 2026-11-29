import re
from pathlib import Path
import fitz
from docx import Document as WordDocument

SUPPORTED_FORMATS = {".pdf", ".docx", ".txt"}
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def extract_pages(path: str | Path) -> list[tuple[int | None, str]]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported file type: {suffix}")
    if suffix == ".pdf":
        with fitz.open(path) as pdf:
            return [(i + 1, clean_text(page.get_text())) for i, page in enumerate(pdf) if page.get_text().strip()]
    if suffix == ".docx":
        doc = WordDocument(path)
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells))
        return [(None, clean_text("\n".join(parts)))]
    return [(None, clean_text(path.read_text(encoding="utf-8", errors="replace")))]

def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Require size > overlap >= 0")
    words = text.split()
    if not words:
        return []
    chunks, current, length = [], [], 0
    for word in words:
        if length + len(word) + 1 > size and current:
            chunks.append(" ".join(current))
            carry, carry_len = [], 0
            for old in reversed(current):
                if carry_len + len(old) + 1 > overlap:
                    break
                carry.insert(0, old); carry_len += len(old) + 1
            current, length = carry, carry_len
        current.append(word); length += len(word) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks

def process_document(path: str | Path) -> list[dict]:
    output = []
    for page, text in extract_pages(path):
        for part in chunk_text(text):
            output.append({"page_number": page, "content": part})
    return output
