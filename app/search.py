"""Pure-Python Turkish-aware TF-IDF cosine similarity search for cited excerpts."""

import math
import re
from collections import Counter

from app.rules import normalize_tr
from app.schemas import SearchHit

TOKEN_RE = re.compile(r"[a-zçğıöşü0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(normalize_tr(text))


def tfidf_search(query: str, documents: list[dict], limit: int = 3) -> list[SearchHit]:
    q_tokens = tokenize(query)
    if not q_tokens or not documents:
        return []

    doc_tokens = [tokenize(f"{d['title']} {d['category']} {d['content']}") for d in documents]
    n_docs = len(documents)

    df: Counter[str] = Counter()
    for tokens in doc_tokens:
        for tok in set(tokens):
            df[tok] += 1

    def build_vec(tokens: list[str]) -> dict[str, float]:
        tf = Counter(tokens)
        total = len(tokens) or 1
        vec: dict[str, float] = {}
        for tok, cnt in tf.items():
            idf = math.log((1 + n_docs) / (1 + df.get(tok, 0))) + 1.0
            vec[tok] = (cnt / total) * idf
        return vec

    def cosine(a: dict[str, float], b: dict[str, float]) -> float:
        dot = sum(val * b.get(k, 0.0) for k, val in a.items())
        norm_a = math.sqrt(sum(v * v for v in a.values()))
        norm_b = math.sqrt(sum(v * v for v in b.values()))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)

    q_vec = build_vec(q_tokens)
    scored: list[tuple[float, dict]] = []
    for doc, tokens in zip(documents, doc_tokens):
        score = cosine(q_vec, build_vec(tokens))
        if score > 0.0:
            scored.append((score, doc))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    hits: list[SearchHit] = []
    for score, doc in scored[:limit]:
        content = doc["content"]
        excerpt = content[:220] + ("..." if len(content) > 220 else "")
        hits.append(
            SearchHit(
                document_id=doc["id"],
                title=doc["title"],
                source=doc["source"],
                category=doc["category"],
                score=round(score, 4),
                excerpt=excerpt,
            )
        )
    return hits
