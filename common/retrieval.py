
"""Semantic search over indexed Research Verifier documents."""

from qdrant_client.http import models

from common.embeddings import embed_query
from common.qdrant_client import get_qdrant

COLLECTION_NAME = "documents"


def semantic_search(
    query: str,
    limit: int = 5,
    document_id: str | None = None,
) -> list[dict]:
    """Find relevant document chunks using cosine similarity."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be blank.")

    if type(limit) is not int or limit <= 0:
        raise ValueError("limit must be a positive integer.")

    query_filter = None

    if document_id is not None:
        query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(value=document_id),
                )
            ]
        )

    vector = embed_query(query)
    client = get_qdrant()

    try:
        response = client.query_points(
            collection_name=COLLECTION_NAME,
            query=vector,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
        )

        results = []

        for point in response.points:
            payload = point.payload or {}

            results.append({
                "score": float(point.score),
                "document_id": payload.get("document_id"),
                "page": payload.get("page"),
                "chunk_index": payload.get("chunk_index"),
                "text": payload.get("text"),
            })

        return results

    finally:
        client.close()
