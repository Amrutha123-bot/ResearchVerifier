"""Rerank retrieved evidence using a cross-encoder."""

from common.reranker import get_reranker


def rerank_results(
    query: str,
    results: list[dict],
    limit: int = 5,
) -> list[dict]:

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be blank.")

    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer.")

    if not results:
        return []

    model = get_reranker()

    pairs = [
        (query, result["text"])
        for result in results
    ]

    scores = model.predict(pairs)
    if len(scores) != len(results):
        raise RuntimeError(
            "Reranker returned a different number of scores than results."
        )

    reranked = []

    for result, score in zip(results, scores):
        reranked.append({
            **result,
            "rerank_score": float(score),
        })

    reranked.sort(
        key=lambda item: item["rerank_score"],
        reverse=True,
    )

    return reranked[:limit]
