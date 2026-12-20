"""BM25 keyword search over stored document chunks."""

import re

from rank_bm25 import BM25Okapi

from common.database import SessionLocal
from common.models import Chunk


def tokenize(text: str) -> list[str]:
    """Convert text into lowercase keyword tokens."""

    return re.findall(r"\b\w+\b", text.lower())


def keyword_search(
    query: str,
    limit: int = 5,
    document_id: str | None = None,
) -> list[dict]:

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be blank.")

    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer.")

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    with SessionLocal() as db:

        chunk_query = db.query(Chunk)

        if document_id is not None:
            chunk_query = chunk_query.filter(
                Chunk.document_id == document_id
            )

        chunks = chunk_query.all()

        if not chunks:
            return []

        corpus = [tokenize(chunk.text) for chunk in chunks]

        if not any(corpus):
            return []

        bm25 = BM25Okapi(corpus)

        scores = bm25.get_scores(query_tokens)

        query_terms = set(query_tokens)

        ranked_results = []

        for chunk, tokens, score in zip(chunks, corpus, scores):

            if not query_terms.intersection(tokens):
                continue

            ranked_results.append({
                "score": float(score),
                "document_id": str(chunk.document_id),
                "page": chunk.page,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
            })

        ranked_results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        return ranked_results[:limit]