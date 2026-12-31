# from qdrant_client import QdrantClient
# from qdrant_client.http import models

# from common.config import QDRANT_URL

# def get_qdrant():
#     return QdrantClient(
#         url=QDRANT_URL,
#         timeout=5
#     )


# def check_qdrant():
#     client = get_qdrant()

#     try:
#         client.get_collections()
#         return True
#     finally:
#         client.close()


# def delete_document_vectors(
#     document_id: str,
#     owner_token: str | None = None,
# ) -> None:
#     """Delete document vectors, optionally limited to one worker."""

#     client = get_qdrant()

#     try:
#         if not client.collection_exists("documents"):
#             return

#         conditions = [
#             models.FieldCondition(
#                 key="document_id",
#                 match=models.MatchValue(value=str(document_id)),
#             )
#         ]

#         if owner_token is not None:
#             conditions.append(
#                 models.FieldCondition(
#                     key="owner_token",
#                     match=models.MatchValue(value=owner_token),
#                 )
#             )

#         client.delete(
#             collection_name="documents",
#             points_selector=models.Filter(must=conditions),
#             wait=True,
#         )
#     finally:
#         client.close()


from qdrant_client import QdrantClient
from qdrant_client.http import models

from common.config import QDRANT_URL, QDRANT_API_KEY


def get_qdrant():
    return QdrantClient(
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        timeout=5,
    )


def check_qdrant():
    client = get_qdrant()

    try:
        client.get_collections()
        return True
    finally:
        client.close()


def delete_document_vectors(
    document_id: str,
    owner_token: str | None = None,
) -> None:
    """Delete document vectors, optionally limited to one worker."""

    client = get_qdrant()

    try:
        if not client.collection_exists("documents"):
            return

        conditions = [
            models.FieldCondition(
                key="document_id",
                match=models.MatchValue(value=str(document_id)),
            )
        ]

        if owner_token is not None:
            conditions.append(
                models.FieldCondition(
                    key="owner_token",
                    match=models.MatchValue(value=owner_token),
                )
            )

        client.delete(
            collection_name="documents",
            points_selector=models.Filter(must=conditions),
            wait=True,
        )
    finally:
        client.close()