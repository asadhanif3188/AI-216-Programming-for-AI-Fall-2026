import pytest

from app.chunking import chunk_document


def test_chunk_document_preserves_source_metadata_and_overlap():
    chunks = chunk_document(
        document_id="guide",
        title="Example Guide",
        source_path="guide.md",
        text="one two three four five six seven eight nine",
        max_words=4,
        overlap_words=1,
    )

    assert len(chunks) == 3
    assert chunks[0]["chunk_id"] == "guide-0000"
    assert chunks[0]["document_id"] == "guide"
    assert chunks[0]["title"] == "Example Guide"
    assert chunks[0]["source_path"] == "guide.md"
    assert chunks[0]["chunk_index"] == 0
    assert chunks[0]["text"] == "one two three four"
    assert chunks[1]["text"] == "four five six seven"
    assert chunks[2]["text"] == "seven eight nine"


def test_chunk_document_returns_empty_list_for_blank_text():
    assert chunk_document("x", "X", "x.md", "   ") == []


@pytest.mark.parametrize(
    "max_words, overlap_words",
    [(0, 0), (4, -1), (4, 4), (4, 5)],
)
def test_chunk_document_rejects_invalid_sizes(max_words, overlap_words):
    with pytest.raises(ValueError):
        chunk_document(
            "x", "X", "x.md", "one two three",
            max_words=max_words,
            overlap_words=overlap_words,
        )
