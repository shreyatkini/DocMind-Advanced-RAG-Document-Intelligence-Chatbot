from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session, joinedload
from app.core.config import settings
from app.database.db import get_db
from app.database.models import Document, Chunk
from app.services.document_processor import process_document, SUPPORTED_FORMATS
from app.services.retrieval import retrieve
from app.services.generation import generate_answer

router = APIRouter()

class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    document_ids: list[int] = []
    history: list[dict] = []

@router.get("/health")
def health():
    return {"status": "healthy", "service": "DocMind API"}

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in SUPPORTED_FORMATS:
        raise HTTPException(400, "Only PDF, DOCX and TXT files are supported.")
    content = await file.read()
    if not content:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {settings.max_upload_mb} MB limit.")
    upload_dir = Path(settings.upload_dir); upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file.filename).name
    target = upload_dir / f"{__import__('uuid').uuid4().hex}_{safe_name}"
    target.write_bytes(content)
    try:
        extracted = process_document(target)
        if not extracted:
            raise ValueError("No readable text was found in the document.")
        doc = Document(filename=safe_name, stored_path=str(target.resolve()))
        db.add(doc); db.flush()
        for index, item in enumerate(extracted):
            db.add(Chunk(document_id=doc.id, chunk_index=index, page_number=item["page_number"], content=item["content"]))
        db.commit(); db.refresh(doc)
        return {"id": doc.id, "filename": doc.filename, "chunks_created": len(extracted), "status": "processed"}
    except Exception as exc:
        db.rollback(); target.unlink(missing_ok=True)
        raise HTTPException(422, f"Document processing failed: {exc}") from exc

@router.get("/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).options(joinedload(Document.chunks)).all()
    return [{"id": d.id, "filename": d.filename, "created_at": d.created_at.isoformat(), "chunks": len(d.chunks)} for d in docs]

@router.delete("/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc: raise HTTPException(404, "Document not found")
    Path(doc.stored_path).unlink(missing_ok=True)
    db.delete(doc); db.commit()
    return {"deleted": document_id}

@router.post("/chat")
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    query = db.query(Chunk).join(Document).options(joinedload(Chunk.document))
    if payload.document_ids:
        query = query.filter(Chunk.document_id.in_(payload.document_ids))
    rows = query.all()
    if not rows: raise HTTPException(404, "Upload at least one document before asking questions.")
    corpus = [{"content": r.content, "page_number": r.page_number, "filename": r.document.filename, "document_id": r.document_id} for r in rows]
    try:
        passages = retrieve(payload.question, corpus, settings.retrieval_top_k)
        answer = generate_answer(payload.question, passages, payload.history)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    sources = [{"filename": p["filename"], "page_number": p.get("page_number"), "excerpt": p["content"][:350], "score": p["relevance_score"]} for p in passages]
    return {"answer": answer, "sources": sources}
