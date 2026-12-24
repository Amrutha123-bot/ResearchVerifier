
"""Tokenizer-based, page-aware chunking for Research Verifier."""
import os
from functools import lru_cache

from transformers import AutoTokenizer


MODEL_NAME = "BAAI/bge-small-en-v1.5"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
MAX_SEQUENCE_LENGTH = 512


@lru_cache(maxsize=1)
def get_tokenizer():
    """Load and reuse the locally cached tokenizer."""

    model_path = os.environ.get(
        "EMBEDDING_MODEL_PATH", MODEL_NAME
    )

    tokenizer = AutoTokenizer.from_pretrained(
        model_path,
        local_files_only=True,
        use_fast=True,
    )

    if not tokenizer.is_fast:
        raise RuntimeError(
            "A fast tokenizer with offset mapping is required."
        )

    return tokenizer


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    """Split text into overlapping token-based chunks."""

    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    if not isinstance(chunk_size, int) or chunk_size <= 0:
        raise ValueError("Chunk size must be a positive integer.")

    if not isinstance(overlap, int) or not 0 <= overlap < chunk_size:
        raise ValueError(
            "Overlap must be between zero and chunk_size - 1."
        )

    tokenizer = get_tokenizer()

    special_tokens = tokenizer.num_special_tokens_to_add(
        pair=False
    )

    max_length = min(
        tokenizer.model_max_length,
        MAX_SEQUENCE_LENGTH,
    )

    if chunk_size + special_tokens > max_length:
        raise ValueError(
            "Chunk size exceeds the model's token capacity."
        )

    if not text.strip():
        return []

    encoded = tokenizer(
        text,
        add_special_tokens=False,
        return_offsets_mapping=True,
        truncation=False,
        verbose=False,
    )

    offsets = encoded["offset_mapping"]
    total_tokens = len(encoded["input_ids"])

    if total_tokens == 0:
        raise ValueError(
            "Nonempty text produced no usable tokens."
        )

    chunks = []
    start = 0

    while start < total_tokens:
        end = min(start + chunk_size, total_tokens)

        while end > start:
            char_start = 0 if start == 0 else offsets[start][0]

            char_end = (
                len(text)
                if end == total_tokens
                else offsets[end - 1][1]
            )

            chunk = text[char_start:char_end]

            token_count = len(
                tokenizer.encode(
                    chunk,
                    add_special_tokens=False,
                    truncation=False,
                    verbose=False,
                )
            )

            if (
                chunk.strip()
                and 0 < token_count <= chunk_size
                and token_count + special_tokens <= max_length
            ):
                break

            end -= 1

        if end <= start:
            raise ValueError(
                f"Unable to create a valid chunk at token {start}."
            )

        chunks.append({
            "chunk_index": len(chunks),
            "text": chunk,
            "token_count": token_count,
            "token_start": start,
            "token_end": end,
            "char_start": char_start,
            "char_end": char_end,
        })

        if end == total_tokens:
            break

        start = max(start + 1, end - overlap)

    return chunks


def chunk_pages(
    pages: list[dict],
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[dict]:
    """Chunk each PDF page independently."""

    results = []

    for page in pages:
        if not page["has_text"]:
            continue

        page_number = page["page"]

        try:
            chunks = chunk_text(
                page["text"],
                chunk_size=chunk_size,
                overlap=overlap,
            )
        except Exception as exc:
            raise ValueError(
                f"Chunking failed on page {page_number}: {exc}"
            ) from exc

        if not chunks:
            raise ValueError(
                f"Page {page_number} contains no usable chunks."
            )

        for chunk in chunks:
            results.append({
                "page": page_number,
                **chunk,
            })

    return results
