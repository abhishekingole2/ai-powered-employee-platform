import pytest

from app.rag.chunking import chunk_text


def test_chunk_text_returns_empty_for_blank_input():
    assert chunk_text("   \n  ") == []


def test_chunk_text_splits_and_overlaps():
    assert chunk_text("abcdefghij", chunk_size=6, chunk_overlap=2) == [
        "abcdef",
        "efghij",
    ]


def test_chunk_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=10, chunk_overlap=10)


def test_chunk_text_rejects_non_positive_size():
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=0)
