
"""Reusable CPU embeddings for Research Verifier."""

import os
from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from common.chunking import MODEL_NAME, MAX_SEQUENCE_LENGTH
from services.ingest_worker.errors import (
    PermanentIngestionError,
    RetryableIngestionError,
)

EMBEDDING_DIM = 384
NORM_TOLERANCE = 1e-4

RETRIEVAL_INSTRUCTION = (
    "Represent this sentence for searching relevant passages: "
)


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load the supported local model once per process."""

    configured_model = os.environ.get(
        "EMBEDDING_MODEL", MODEL_NAME
    )

    if configured_model != MODEL_NAME:
        raise PermanentIngestionError(
            f"Unsupported embedding model: {configured_model}"
        )

    try:
        model_path = os.environ.get(
            "EMBEDDING_MODEL_PATH", MODEL_NAME
        )

        model = SentenceTransformer(
            model_path,
            device="cpu",
            local_files_only=True,
        )
    except Exception as exc:
        raise RetryableIngestionError(
            f"Failed to load embedding model: {exc}"
        ) from exc

    if model.get_embedding_dimension() != EMBEDDING_DIM:
        raise RuntimeError("Unexpected embedding dimension.")

    return model


def _check_token_length(model, text: str) -> None:
    """Reject inputs that would be silently truncated."""

    tokenizer = model.tokenizer

    max_length = min(
        MAX_SEQUENCE_LENGTH,
        model.max_seq_length,
        tokenizer.model_max_length,
    )

    tokens = tokenizer.encode(
        text,
        add_special_tokens=True,
        truncation=False,
        verbose=False,
    )

    if len(tokens) > max_length:
        raise ValueError(
            f"Text exceeds maximum token length of "
            f"{max_length}: got {len(tokens)} tokens."
        )


def _validate_embeddings(
    embeddings,
    expected_count: int,
) -> list[list[float]]:
    """Validate vector shape, values and normalization."""

    vectors = np.asarray(embeddings)

    if vectors.ndim != 2:
        raise ValueError("Expected a 2-D embeddings array.")

    if vectors.shape[0] != expected_count:
        raise ValueError(
            f"Expected {expected_count} embeddings, "
            f"got {vectors.shape[0]}."
        )

    if vectors.shape[1] != EMBEDDING_DIM:
        raise ValueError(
            f"Expected {EMBEDDING_DIM}-dimensional embeddings."
        )

    if vectors.dtype.kind != "f":
        raise ValueError("Embeddings must contain floating-point values.")

    if not np.isfinite(vectors).all():
        raise ValueError("Embeddings contain non-finite values.")

    norms = np.linalg.norm(
        vectors.astype(np.float64),
        axis=1,
    )

    if np.any(norms == 0):
        raise ValueError("Embedding contains a zero vector.")

    if np.any(np.abs(norms - 1.0) > NORM_TOLERANCE):
        raise ValueError(
            "Embedding L2 norm must be approximately unit."
        )

    return vectors.astype(float).tolist()


def _encode(
    texts: list[str],
    batch_size: int,
) -> list[list[float]]:
    """Encode validated text without implicit model prompts."""

    model = get_embedding_model()

    for text in texts:
        _check_token_length(model, text)

    try:
        embeddings = model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
            convert_to_numpy=True,
            prompt="",
        )
    except Exception as exc:
        raise RetryableIngestionError(
            f"Embedding generation failed: {exc}"
        ) from exc

    return _validate_embeddings(
        embeddings,
        expected_count=len(texts),
    )


def embed_texts(
    texts: list[str],
    batch_size: int = 16,
) -> list[list[float]]:
    """Generate normalized document passage embeddings."""

    if not isinstance(texts, list):
        raise TypeError("texts must be a list of strings.")

    if type(batch_size) is not int or batch_size <= 0:
        raise ValueError(
            "batch_size must be a positive integer."
        )

    for index, text in enumerate(texts):
        if not isinstance(text, str):
            raise TypeError(
                f"Element {index} in texts is not a string."
            )

        if not text.strip():
            raise ValueError(
                f"Passage {index} must not be blank."
            )

    if not texts:
        return []

    return _encode(texts, batch_size)


def embed_query(query: str) -> list[float]:
    """Generate a BGE retrieval query embedding."""

    if not isinstance(query, str):
        raise TypeError("query must be a string.")

    if not query.strip():
        raise ValueError("Query must not be blank.")

    while query.startswith(RETRIEVAL_INSTRUCTION):
        query = query[len(RETRIEVAL_INSTRUCTION):]

    if not query.strip():
        raise ValueError("Query must not be blank.")

    instructed_query = RETRIEVAL_INSTRUCTION + query

    return _encode(
        [instructed_query],
        batch_size=1,
    )[0]
