"""Hybrid retrieval using dense search and BM25."""

from common.retrieval import semantic_search
from common.keyword_retrieval import keyword_search


def hybrid_search(
    query: str,
    limit: int = 5,
    document_id: str | None = None,
) -> list[dict]:

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be blank.")

    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer.")

    # Retrieve more candidates before fusion
    candidate_limit = limit * 2

    dense_results = semantic_search(
        query,
        limit=candidate_limit,
        document_id=document_id,
    )

    keyword_results = keyword_search(
        query,
        limit=candidate_limit,
        document_id=document_id,
    )

    # Reciprocal Rank Fusion
    k = 60
    fused = {}

    for source, results in [
        ("dense", dense_results),
        ("keyword", keyword_results),
    ]:

        for rank, result in enumerate(results, start=1):

            key = (
                result["document_id"],
                result["page"],
                result["chunk_index"],
            )

            if key not in fused:
                fused[key] = {
                    **result,
                    "score": 0.0,
                    "sources": [],
                }

            fused[key]["score"] += 1 / (k + rank)
            fused[key]["sources"].append(source)

    ranked = sorted(
        fused.values(),
        key=lambda item: item["score"],
        reverse=True,
    )

    return ranked[:limit]