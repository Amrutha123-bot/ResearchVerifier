"""Retrieve relevant document evidence using hybrid search and reranking.

    Args:
        query: Claim or question used to find relevant evidence.
        limit: Maximum number of final evidence results to return.
        document_id: Optional document ID to restrict retrieval.

    Returns:
        A ranked list of relevant document evidence.

    Raises:
        ValueError: If the query is blank or limit is not positive.
    """

from common.hybrid_retrieval import hybrid_search
from common.rerank import rerank_results


def retrieve_evidence(
    query: str,
    limit: int = 5,
    document_id: str | None = None,
) -> list[dict]:
    """Retrieve and rerank document evidence."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be blank.")

    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer.")

    candidates = hybrid_search(
        query=query,
        limit=limit * 2,
        document_id=document_id,
    )

    return rerank_results(
        query=query,
        results=candidates,
        limit=limit,
    )
