"""Pure-Python BM25 scorer fallback when libsqlite3/FTS5 is absent at runtime."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

_TOK_RE = re.compile(r"[a-zA-Z0-9]+")


@dataclass(frozen=True)
class ChunkRecord:
    citation_id: str
    doc_id: str
    section: str
    title: str
    url: str
    verified_date: str
    bureau: str
    topics: tuple[str, ...]
    body: str


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in _TOK_RE.findall(text) if len(t) >= 2]


def _field_bm25(
    query_tokens: list[str],
    docs_tokens: list[list[str]],
    weight: float,
    k1: float = 1.2,
    b: float = 0.75,
) -> list[float]:
    n_docs = len(docs_tokens)
    if n_docs == 0:
        return []
    avg_len = sum(len(d) for d in docs_tokens) / max(1, n_docs)
    df: Counter[str] = Counter()
    tfs: list[Counter[str]] = []
    for doc in docs_tokens:
        c = Counter(doc)
        tfs.append(c)
        for tok in c:
            df[tok] += 1

    scores = [0.0] * n_docs
    for idx, c in enumerate(tfs):
        dl = len(docs_tokens[idx])
        denom_norm = k1 * (1.0 - b + b * (dl / max(1.0, avg_len)))
        total = 0.0
        for q in query_tokens:
            # Support simple prefix/stem match like FTS5 porter tokenizer
            tf = sum(cnt for term, cnt in c.items() if term == q or term.startswith(q[:5]))
            if tf <= 0:
                continue
            doc_freq = max(1, df.get(q, 1))
            idf = math.log(1.0 + (n_docs - doc_freq + 0.5) / (doc_freq + 0.5))
            total += idf * ((tf * (k1 + 1.0)) / (tf + denom_norm))
        scores[idx] = total * weight
    return scores


def score_bm25_fallback(
    query_tokens: list[str], chunks: list[ChunkRecord], top_k: int = 4
) -> list[tuple[ChunkRecord, float]]:
    """Rank corpus chunks using field-weighted BM25 (title 2.0, topics 2.5, body 1.0)."""
    if not query_tokens or not chunks:
        return []
    title_s = _field_bm25(query_tokens, [_tokens(c.title) for c in chunks], 2.0)
    topic_s = _field_bm25(query_tokens, [_tokens(" ".join(c.topics)) for c in chunks], 2.5)
    body_s = _field_bm25(query_tokens, [_tokens(c.body) for c in chunks], 1.0)

    scored: list[tuple[ChunkRecord, float]] = []
    for idx, chunk in enumerate(chunks):
        raw = title_s[idx] + topic_s[idx] + body_s[idx]
        if raw > 0.0:
            calibrated = round(min(1.0, raw / (raw + 2.0)), 4)
            scored.append((chunk, calibrated))
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:top_k]
