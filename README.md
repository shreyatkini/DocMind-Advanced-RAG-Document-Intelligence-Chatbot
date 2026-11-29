# DocMind — Advanced RAG Document Intelligence

DocMind is a full-stack document question-answering application. Users upload PDF, DOCX, and TXT files, then ask natural-language questions. The backend extracts and chunks text, combines dense semantic retrieval with BM25 keyword retrieval, reranks candidates with a Cross-Encoder, and generates evidence-grounded answers through an LLM with source references.

## Features
- PDF, DOCX, TXT ingestion with source/page metadata
- Text normalization and overlapping chunks
- Dense embeddings using Sentence Transformers
- Hybrid retrieval: semantic similarity + BM25
- Cross-Encoder reranking
- Context-aware chat history
- Evidence-grounded generation and source excerpts
- Document listing and deletion
- React dashboard and FastAPI Swagger documentation

## Prerequisites
- Python 3.11 or 3.12 recommended
- Node.js 20 or later
- OpenAI API key for answer generation
- Internet access on first run to download embedding/reranker models

## Run the backend (Windows PowerShell)
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set OPENAI_API_KEY
uvicorn app.main:app --reload
```
Open http://localhost:8000/docs to test the API.

## Run the backend (macOS/Linux)
```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set OPENAI_API_KEY
uvicorn app.main:app --reload
```

## Run the frontend (second terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Important configuration
The application intentionally does not include API credentials. Add your own key to `backend/.env`. Never commit `.env` to GitHub. The first question may take longer because Sentence Transformers downloads its models. The current starter uses SQLite for metadata and stores chunk text in the database; dense vectors are generated at query time for this assignment-ready baseline. For larger corpora, replace this with a persistent FAISS/Qdrant index and background ingestion workers.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/documents/upload` | Upload and process a document |
| GET | `/api/v1/documents` | List uploaded documents |
| DELETE | `/api/v1/documents/{id}` | Delete a document |
| POST | `/api/v1/chat` | Ask a question over selected documents |

## Tests
From `backend/`, activate the environment and run:
```bash
pytest -q
```

## Limitations and next production steps
- OCR is not included; scanned PDFs require an OCR pipeline.
- The current baseline computes embeddings over stored chunks during retrieval. Persist vectors in FAISS/Qdrant for larger datasets.
- Add authentication, per-user authorization, malware scanning, rate limits, audit logging, background jobs, and encrypted object storage before public deployment.
- The UI is a functional assignment baseline, not a hardened multi-tenant product.

## Academic integrity / demonstration
Use documents you are permitted to process. Demonstrate with a small public or self-authored sample document. Explain the retrieval, reranking, and grounding stages during the viva; do not claim that the system eliminates hallucinations completely.
