from functools import lru_cache
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer, CrossEncoder
from rank_bm25 import BM25Okapi
from app.core.config import settings

@lru_cache(maxsize=1)
def embedder():
    return SentenceTransformer(settings.embedding_model)

@lru_cache(maxsize=1)
def reranker():
    return CrossEncoder(settings.reranker_model)

def retrieve(query: str, chunks: list[dict], top_k: int = 8) -> list[dict]:
    """Hybrid dense/lexical retrieval followed by Cross-Encoder reranking.

    The FAISS index is built from the currently selected chunk collection for
    this request. For larger deployments, persist and incrementally update it.
    """
    if not chunks:
        return []
    texts = [c["content"] for c in chunks]
    query_vector = embedder().encode([query], normalize_embeddings=True).astype("float32")
    passage_vectors = embedder().encode(texts, normalize_embeddings=True, show_progress_bar=False).astype("float32")

    # Inner product over L2-normalized vectors is cosine similarity.
    index = faiss.IndexFlatIP(passage_vectors.shape[1])
    index.add(passage_vectors)
    dense_scores, dense_indices = index.search(query_vector, len(chunks))
    semantic = np.zeros(len(chunks), dtype=float)
    semantic[dense_indices[0]] = dense_scores[0]

    tokenized = [text.lower().split() for text in texts]
    bm25 = BM25Okapi(tokenized)
    lexical = np.asarray(bm25.get_scores(query.lower().split()), dtype=float)

    def normalize(values):
        span = values.max() - values.min()
        return (values - values.min()) / span if span > 1e-9 else np.zeros_like(values)

    hybrid = 0.65 * normalize(semantic) + 0.35 * normalize(lexical)
    candidate_ids = np.argsort(hybrid)[::-1][:min(len(chunks), max(top_k * 3, top_k))]
    candidates = [chunks[i] for i in candidate_ids]
    scores = reranker().predict([(query, item["content"]) for item in candidates])
    ranked = sorted(zip(candidates, scores), key=lambda pair: float(pair[1]), reverse=True)
    return [{**item, "relevance_score": round(float(score), 4)} for item, score in ranked[:top_k]]
