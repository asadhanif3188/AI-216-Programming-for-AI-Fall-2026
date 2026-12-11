from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class DocumentChunk:
    chunk_id: str
    document_id: str
    title: str
    source_path: str
    chunk_index: int
    text: str


def chunk_document(
    document_id: str,
    title: str,
    source_path: str,
    text: str,
    max_words: int = 100,
    overlap_words: int = 20,
) -> list[dict]:
    """Split text into overlapping word chunks and preserve source metadata."""
    # TODO:
    # 1. Validate max_words and overlap_words.
    # 2. Split text into words.
    # 3. Return [] for empty/whitespace-only input.
    # 4. Build DocumentChunk records with stable IDs:
    #       f"{document_id}-{chunk_index:04d}"
    # 5. Advance the next chunk start by end - overlap_words.
    # 6. Convert each dataclass to a dictionary with asdict().
    raise NotImplementedError("Implement chunk_document().")
