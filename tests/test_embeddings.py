
"""Unit tests for the reusable embedding module."""

from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from common import embeddings as emb
from services.ingest_worker.errors import (
    PermanentIngestionError,
    RetryableIngestionError,
)

DIM = emb.EMBEDDING_DIM
UNIT = np.ones(DIM, dtype=np.float32) / np.sqrt(DIM)


@pytest.fixture(autouse=True)
def reset_model_cache(monkeypatch):
    monkeypatch.setenv("EMBEDDING_MODEL", emb.MODEL_NAME)
    emb.get_embedding_model.cache_clear()
    yield
    emb.get_embedding_model.cache_clear()


@pytest.fixture
def mock_model():
    with patch.object(emb, "SentenceTransformer") as constructor:
        model = constructor.return_value

        model.get_embedding_dimension.return_value = DIM
        model.max_seq_length = 512
        model.tokenizer.model_max_length = 512

        model.tokenizer.encode.side_effect = (
            lambda text, **kwargs: [1] * (len(text.split()) + 2)
        )

        model.encode.side_effect = (
            lambda texts, **kwargs: np.tile(
                UNIT, (len(texts), 1)
            )
        )

        yield constructor, model


def test_model_caching(mock_model):
    constructor, model = mock_model

    assert emb.get_embedding_model() is model
    assert emb.get_embedding_model() is model
    constructor.assert_called_once()


def test_model_loading_configuration(mock_model):
    constructor, _ = mock_model

    emb.get_embedding_model()

    constructor.assert_called_once_with(
        emb.MODEL_NAME,
        device="cpu",
        local_files_only=True,
    )


def test_unsupported_model(monkeypatch, mock_model):
    constructor, _ = mock_model
    monkeypatch.setenv("EMBEDDING_MODEL", "unsupported-model")

    with pytest.raises(PermanentIngestionError, match="Unsupported"):
        emb.get_embedding_model()

    constructor.assert_not_called()


def test_incompatible_model_dimension(mock_model):
    _, model = mock_model
    model.get_embedding_dimension.return_value = 768

    with pytest.raises(RuntimeError, match="dimension"):
        emb.get_embedding_model()


def test_single_passage(mock_model):
    result = emb.embed_texts(["Research Verifier"])

    assert len(result) == 1
    assert len(result[0]) == DIM
    assert all(type(value) is float for value in result[0])


def test_multiple_passages(mock_model):
    result = emb.embed_texts(["First", "Second", "Third"])

    assert len(result) == 3
    assert all(len(vector) == DIM for vector in result)


def test_empty_input(mock_model):
    constructor, _ = mock_model

    assert emb.embed_texts([]) == []
    constructor.assert_not_called()


@pytest.mark.parametrize("value", [None, "text", 123, ("text",)])
def test_invalid_input_type(value):
    with pytest.raises(TypeError):
        emb.embed_texts(value)


def test_invalid_passage_type():
    with pytest.raises(TypeError):
        emb.embed_texts(["valid", 123])


@pytest.mark.parametrize("value", ["", " ", "\n\t"])
def test_blank_passage(value):
    with pytest.raises(ValueError, match="blank"):
        emb.embed_texts([value])


@pytest.mark.parametrize("size", [0, -1, 1.5, True, "16"])
def test_invalid_batch_size(size):
    with pytest.raises(ValueError, match="batch_size"):
        emb.embed_texts(["text"], batch_size=size)


def test_batch_configuration(mock_model):
    _, model = mock_model

    emb.embed_texts(["First", "Second"], batch_size=8)

    model.encode.assert_called_once_with(
        ["First", "Second"],
        batch_size=8,
        normalize_embeddings=True,
        show_progress_bar=False,
        convert_to_numpy=True,
        prompt="",
    )


def test_passage_ordering(mock_model):
    _, model = mock_model

    vectors = np.eye(DIM, dtype=np.float32)[:3]
    model.encode.side_effect = None
    model.encode.return_value = vectors

    result = emb.embed_texts(["First", "Second", "Third"])

    assert result == vectors.tolist()
    assert model.encode.call_args.args[0] == [
        "First", "Second", "Third"
    ]


def test_original_passage_preserved(mock_model):
    _, model = mock_model

    text = "Research Verifier: AI & Cybersecurity!"
    emb.embed_texts([text])

    assert model.encode.call_args.args[0] == [text]
    assert model.encode.call_args.kwargs["prompt"] == ""


def test_exact_token_limit(mock_model):
    _, model = mock_model

    result = emb.embed_texts(["research " * 510])

    assert len(result) == 1
    model.encode.assert_called_once()


def test_oversized_passage(mock_model):
    _, model = mock_model

    with pytest.raises(ValueError, match="maximum token length"):
        emb.embed_texts(["research " * 511])

    model.encode.assert_not_called()


def test_actual_model_limit_respected(mock_model):
    _, model = mock_model
    model.max_seq_length = 128

    with pytest.raises(ValueError, match="128"):
        emb.embed_texts(["research " * 127])

    model.encode.assert_not_called()


def test_query_instruction(mock_model):
    _, model = mock_model

    result = emb.embed_query("Find reliable evidence")

    assert len(result) == DIM

    model.encode.assert_called_once_with(
        [emb.RETRIEVAL_INSTRUCTION + "Find reliable evidence"],
        batch_size=1,
        normalize_embeddings=True,
        show_progress_bar=False,
        convert_to_numpy=True,
        prompt="",
    )


def test_query_instruction_not_duplicated(mock_model):
    _, model = mock_model

    query = emb.RETRIEVAL_INSTRUCTION * 2 + "Find evidence"

    emb.embed_query(query)

    assert model.encode.call_args.args[0] == [
        emb.RETRIEVAL_INSTRUCTION + "Find evidence"
    ]


@pytest.mark.parametrize("query", ["", " ", "\n\t"])
def test_blank_query(query):
    with pytest.raises(ValueError, match="blank"):
        emb.embed_query(query)


def test_invalid_query_type():
    with pytest.raises(TypeError):
        emb.embed_query(123)


def test_instruction_only_query():
    with pytest.raises(ValueError, match="blank"):
        emb.embed_query(emb.RETRIEVAL_INSTRUCTION)


def test_query_instruction_token_limit(mock_model):
    _, model = mock_model

    query = "research " * 510

    with pytest.raises(ValueError, match="maximum token length"):
        emb.embed_query(query)

    model.encode.assert_not_called()


def test_incorrect_passage_count(mock_model):
    _, model = mock_model
    model.encode.side_effect = None
    model.encode.return_value = np.tile(UNIT, (2, 1))

    with pytest.raises(ValueError, match="Expected 1 embeddings"):
        emb.embed_texts(["text"])


def test_incorrect_query_count(mock_model):
    _, model = mock_model
    model.encode.side_effect = None
    model.encode.return_value = np.tile(UNIT, (2, 1))

    with pytest.raises(ValueError, match="Expected 1 embeddings"):
        emb.embed_query("query")


@pytest.mark.parametrize(
    "bad_output, message",
    [
        (np.ones(DIM), "2-D"),
        (np.ones((1, 768)), "384-dimensional"),
        (np.full((1, DIM), np.nan), "non-finite"),
        (np.full((1, DIM), np.inf), "non-finite"),
        (np.zeros((1, DIM)), "zero vector"),
        (np.array([UNIT * 1.01]), "approximately unit"),
        (np.ones((1, DIM), dtype=int), "floating-point"),
    ],
)
def test_invalid_embedding_output(
    mock_model, bad_output, message
):
    _, model = mock_model
    model.encode.side_effect = None
    model.encode.return_value = bad_output

    with pytest.raises(ValueError, match=message):
        emb.embed_texts(["text"])


def test_valid_normalization(mock_model):
    result = emb.embed_texts(["First", "Second"])
    vectors = np.asarray(result)

    assert np.isfinite(vectors).all()

    np.testing.assert_allclose(
        np.linalg.norm(vectors, axis=1),
        1.0,
        atol=emb.NORM_TOLERANCE,
        rtol=0,
    )


def test_model_loading_failure(mock_model):
    constructor, _ = mock_model
    constructor.side_effect = RuntimeError("Model unavailable")

    with pytest.raises(RetryableIngestionError, match="Failed to load"):
        emb.get_embedding_model()


def test_encoding_failure(mock_model):
    _, model = mock_model
    model.encode.side_effect = RuntimeError("Encoding failed")

    with pytest.raises(RetryableIngestionError, match="generation failed"):
        emb.embed_texts(["text"])
