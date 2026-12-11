import json
from pathlib import Path
from typing import Any

import numpy as np

from app.chunking import chunk_document
from app.embeddings import embed_texts


def load_document_chunks(documents_directory: Path) -> list[dict]:
    """Read sorted Markdown files and return chunk records."""
    # TODO:
    # - Iterate over sorted(documents_directory.glob("*.md")).
    # - Read UTF-8 text and skip empty files.
    # - Use path.stem as document_id.
    # - Create a readable title from the file name.
    # - Call chunk_document() and extend the result list.
    # - Raise ValueError if no non-empty chunks were created.
    raise NotImplementedError("Implement load_document_chunks().")


def build_index(
    client: Any,
    documents_directory: Path,
    index_directory: Path,
    embedding_model: str,
) -> None:
    """Build and persist chunks, vectors, and index metadata."""
    # TODO:
    # - Load chunks and extract their text.
    # - Call embed_texts().
    # - Convert vectors to a float32 NumPy matrix.
    # - Verify a 2-D matrix and row/chunk alignment.
    # - Save vectors.npy, chunks.json, and metadata.json.
    # - Metadata must include embedding_model, dimensions,
    #   chunk_count, and index_format_version.
    raise NotImplementedError("Implement build_index().")
