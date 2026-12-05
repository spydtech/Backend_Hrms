import pytest

from app.ai.chunking import chunk_text


def test_chunk_text_returns_no_chunks_for_empty_input():
    assert chunk_text(" \n\t ") == []


def test_chunk_text_splits_long_text_into_bounded_overlapping_chunks():
    text = "company policy sentence. " * 100

    chunks = chunk_text(text, chunk_size=200, overlap=40)

    assert len(chunks) > 1
    assert all(0 < len(chunk) <= 200 for chunk in chunks)
    assert chunks[0].startswith("company policy")
    assert chunks[0][-10:] in chunks[1]
    assert chunks[-1].endswith("sentence.")


@pytest.mark.parametrize(
    ("chunk_size", "overlap"),
    [(0, 0), (10, -1), (10, 10)],
)
def test_chunk_text_rejects_invalid_chunk_configuration(chunk_size, overlap):
    with pytest.raises(ValueError):
        chunk_text("some text", chunk_size=chunk_size, overlap=overlap)
