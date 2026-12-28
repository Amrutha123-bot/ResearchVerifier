"""Cross-encoder reranking for retrieved evidence."""

import os
from functools import lru_cache

from sentence_transformers import CrossEncoder

RERANKER_MODEL = os.getenv("RERANKER_MODEL_PATH", "cross-encoder/ms-marco-MiniLM-L-6-v2")


@lru_cache(maxsize=1)
def get_reranker():
    """Load the cached reranking model once per process."""

    return CrossEncoder(
        RERANKER_MODEL,
        device="cpu",
        local_files_only=True,
    )
