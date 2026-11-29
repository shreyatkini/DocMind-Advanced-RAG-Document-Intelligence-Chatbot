# DocMind Architecture

## Overview
DocMind has a React presentation layer, a FastAPI application layer, a document processing pipeline, a hybrid retrieval pipeline, an LLM generation layer, and a relational metadata store.

## Ingestion sequence
1. Browser sends a multipart file upload.
2. API validates extension and file size.
3. Processor extracts text from PDF/DOCX/TXT and preserves page numbers where available.
4. Text is normalized and split into overlapping chunks.
5. Document and chunk records are persisted in SQLite.

## Query sequence
1. User question and selected document IDs reach `/api/v1/chat`.
2. Backend loads eligible chunks.
3. Sentence Transformer embeds query and passages; cosine similarity produces dense scores.
4. BM25 produces lexical relevance scores.
5. Scores are normalized and combined (65% semantic, 35% lexical) to select candidates.
6. Cross-Encoder reranks candidates against the question.
7. Top passages and limited recent conversation history are sent to the LLM.
8. System prompt requires evidence-only answers and `[S#]` citations.
9. API returns answer plus source file, page, excerpt, and relevance score.

## Design considerations
- Retrieval and generation are separate services, making the LLM replaceable.
- Metadata is retained with each chunk to support traceability.
- File extension and size are validated before processing.
- API keys are loaded from environment variables.
- SQLite is suitable for a small academic prototype; production deployments should use PostgreSQL and a persistent vector database.
