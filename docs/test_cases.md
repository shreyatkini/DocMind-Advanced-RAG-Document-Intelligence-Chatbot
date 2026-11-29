# DocMind Test Plan

| ID | Test | Expected result |
|---|---|---|
| TC01 | GET `/api/v1/health` | Healthy JSON response |
| TC02 | Upload valid text file | Document stored and chunks created |
| TC03 | Upload PDF | Text extracted with page references |
| TC04 | Upload DOCX | Paragraph and table text extracted |
| TC05 | Upload unsupported extension | HTTP 400 |
| TC06 | Upload empty file | HTTP 400 |
| TC07 | Upload file over configured limit | HTTP 413 |
| TC08 | Ask question with no documents | HTTP 404 with helpful message |
| TC09 | Ask answerable question | Grounded answer with source references |
| TC10 | Ask unanswerable question | Assistant indicates evidence is insufficient |
| TC11 | Delete document | Document and chunks removed |
| TC12 | Restart backend | Metadata remains in SQLite |

## Evaluation measures
- Retrieval precision@k: fraction of retrieved passages judged relevant.
- Mean reciprocal rank (MRR): rank of first relevant passage.
- Answer faithfulness: whether claims are supported by retrieved context.
- Citation correctness: whether cited sources support the associated claims.
- Latency: time spent in embedding, retrieval, reranking, and generation.

Run the automated unit tests with `pytest -q` from the backend directory. Manual API and UI tests are required for end-to-end validation.
