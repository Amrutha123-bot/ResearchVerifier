from qdrant_client import QdrantClient
from common.config import QDRANT_URL


def get_qdrant():
    return QdrantClient(
        url=QDRANT_URL,
        timeout=5
    )


def check_qdrant():
    client = get_qdrant()

    try:
        client.get_collections()
        return True
    finally:
        client.close()