"""Document retrieval for claim verification.

Reuses common.retrieval.semantic_search() directly. Does not duplicate
embedding or Qdrant logic, does not create PostgreSQL Evidence records
(which require a valid verdict_id), and does not enforce search-count
budgets — those are handled by the calling workflow.
"""


from common.retrieval import semantic_search


def retrieve_evidence(
    query: str,
    limit: int = 5,
    document_id: str | None = None,
) -> list[dict]:
    """Retrieve document chunks relevant to a claim query.

    Args:
        query: The claim text to search for.
        limit: Maximum number of results to return (default 5).
        document_id: Optional UUID string to filter results to a single
            indexed document. Pass None to search the full collection.

    Returns:
        A list of result dicts, each containing:
            - score: float — cosine similarity from Qdrant
            - document_id: str — UUID of the source document
            - page: int — one-based page number from PDF
            - chunk_index: int — chunk index within the page
            - text: str — the chunk text content

    Raises:
        ValueError: If the query is blank or limit is not a positive integer.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be blank.")

    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer.")

    results = semantic_search(
        query=query,
        limit=limit,
        document_id=document_id,
    )

    return results