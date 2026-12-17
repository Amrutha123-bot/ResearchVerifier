
import pytest

from common.chunking import (
    get_tokenizer,
    chunk_text,
    chunk_pages,
)


def test_tokenizer_cached():
    assert get_tokenizer() is get_tokenizer()


def test_short_text():
    text = "Research Verifier checks factual claims."
    chunks = chunk_text(text)

    assert len(chunks) == 1
    assert chunks[0]["text"] == text
    assert chunks[0]["chunk_index"] == 0


@pytest.mark.parametrize("text", ["", " ", "\n\t"])
def test_empty_text(text):
    assert chunk_text(text) == []


def test_single_character():
    chunks = chunk_text("A")

    assert len(chunks) == 1
    assert chunks[0]["text"] == "A"


def test_original_text_preserved():
    text = "Research Verifier: AI, Python & Cybersecurity!"
    chunks = chunk_text(text)

    assert chunks[0]["text"] == text


def test_long_text_chunking():
    text = "research " * 1200
    chunks = chunk_text(text)

    assert len(chunks) == 3
    assert [c["token_count"] for c in chunks] == [
        500, 500, 300
    ]


def test_token_overlap():
    chunks = chunk_text("research " * 1200)

    for previous, current in zip(chunks, chunks[1:]):
        assert previous["token_end"] - current["token_start"] == 50


def test_exact_chunk_boundary():
    chunks = chunk_text("research " * 500)

    assert len(chunks) == 1
    assert chunks[0]["token_count"] == 500


def test_no_redundant_final_chunk():
    chunks = chunk_text("research " * 950)

    assert len(chunks) == 2


def test_zero_overlap():
    chunks = chunk_text(
        "research " * 1000,
        overlap=0,
    )

    assert len(chunks) == 2
    assert chunks[0]["token_end"] == chunks[1]["token_start"]


def test_model_token_limit():
    tokenizer = get_tokenizer()
    chunks = chunk_text(
        "Research Verifier checks cybersecurity evidence. " * 300
    )

    for chunk in chunks:
        tokens = tokenizer.encode(
            chunk["text"],
            add_special_tokens=True,
            truncation=False,
        )

        assert len(tokens) <= 512
        assert chunk["token_count"] <= 500


def test_character_offsets():
    text = "Research Verifier checks factual claims. " * 300

    for chunk in chunk_text(text):
        assert chunk["text"] == text[
            chunk["char_start"]:chunk["char_end"]
        ]


def test_source_token_coverage():
    text = "Research Verifier checks reliable evidence. " * 300
    tokenizer = get_tokenizer()

    total_tokens = len(tokenizer.encode(
        text,
        add_special_tokens=False,
        truncation=False,
        verbose=False,
    ))

    covered = set()

    for chunk in chunk_text(text):
        covered.update(range(
            chunk["token_start"],
            chunk["token_end"],
        ))

    assert covered == set(range(total_tokens))


def test_deterministic_chunking():
    text = "Research Verifier " * 600

    assert chunk_text(text) == chunk_text(text)


@pytest.mark.parametrize(
    "size, overlap",
    [
        (0, 0),
        (-1, 0),
        (500, -1),
        (500, 500),
        (500, 501),
        (511, 50),
    ],
)
def test_invalid_configuration(size, overlap):
    with pytest.raises(ValueError):
        chunk_text(
            "Research",
            chunk_size=size,
            overlap=overlap,
        )


def test_invalid_text_type():
    with pytest.raises(TypeError):
        chunk_text(None)


def test_page_metadata():
    pages = [
        {"page": 1, "text": "First page", "has_text": True},
        {"page": 2, "text": None, "has_text": False},
        {"page": 3, "text": "Third page", "has_text": True},
    ]

    chunks = chunk_pages(pages)

    assert [c["page"] for c in chunks] == [1, 3]
    assert [c["chunk_index"] for c in chunks] == [0, 0]


def test_no_cross_page_chunks():
    pages = [
        {
            "page": 1,
            "text": "research " * 600,
            "has_text": True,
        },
        {
            "page": 2,
            "text": "evidence " * 600,
            "has_text": True,
        },
    ]

    chunks = chunk_pages(pages)

    for chunk in chunks:
        if chunk["page"] == 1:
            assert "evidence" not in chunk["text"]
        else:
            assert "research" not in chunk["text"]


def test_page_chunking_failure():
    pages = [
        {"page": 4, "text": None, "has_text": True}
    ]

    with pytest.raises(ValueError, match="page 4"):
        chunk_pages(pages)
