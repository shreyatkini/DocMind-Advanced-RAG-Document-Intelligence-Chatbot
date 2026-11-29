from openai import OpenAI
from app.core.config import settings

SYSTEM_PROMPT = """You are DocMind, a careful document research assistant. Answer using only the supplied context. If the context does not contain the answer, say so clearly. Do not invent facts. Cite supporting passages inline using [S1], [S2], etc. Distinguish direct evidence from inference."""

def generate_answer(question: str, passages: list[dict], history: list[dict] | None = None) -> str:
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured. Add it to backend/.env.")
    client = OpenAI(api_key=settings.openai_api_key)
    context = "\n\n".join(f"[S{i+1}] File: {p['filename']} | Page: {p.get('page_number') or 'N/A'}\n{p['content']}" for i, p in enumerate(passages))
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in (history or [])[-6:]:
        if item.get("role") in {"user", "assistant"}:
            messages.append({"role": item["role"], "content": str(item.get("content", ""))[:4000]})
    messages.append({"role": "user", "content": f"Question: {question}\n\nEvidence:\n{context}\n\nAnswer with citations."})
    result = client.chat.completions.create(model=settings.openai_model, messages=messages, temperature=0.1)
    return result.choices[0].message.content or "I could not generate an answer."
