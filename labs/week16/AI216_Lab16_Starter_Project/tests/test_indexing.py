import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from app.indexing import build_index, load_document_chunks


class FakeEmbeddings:
    def create(self, model, input, encoding_format):
        data = [
            SimpleNamespace(index=i, embedding=[float(i + 1), 0.0, 1.0])
            for i in range(len(input))
        ]
        return SimpleNamespace(data=data)


class FakeClient:
    def __init__(self):
        self.embeddings = FakeEmbeddings()


def test_load_document_chunks_reads_sorted_markdown(tmp_path):
    docs = tmp_path / "documents"
    docs.mkdir()
    (docs / "zeta.md").write_text("last document", encoding="utf-8")
    (docs / "alpha.md").write_text("first document", encoding="utf-8")
    (docs / "empty.md").write_text("   ", encoding="utf-8")

    chunks = load_document_chunks(docs)

    assert [item["document_id"] for item in chunks] == ["alpha", "zeta"]
    assert chunks[0]["source_path"].endswith("alpha.md")


def test_build_index_persists_aligned_files(tmp_path):
    docs = tmp_path / "documents"
    docs.mkdir()
    (docs / "guide.md").write_text("one two three", encoding="utf-8")
    index_dir = tmp_path / "index"

    build_index(FakeClient(), docs, index_dir, "fake-embedding-model")

    chunks = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
    metadata = json.loads((index_dir / "metadata.json").read_text(encoding="utf-8"))
    vectors = np.load(index_dir / "vectors.npy", allow_pickle=False)

    assert len(chunks) == 1
    assert vectors.shape == (1, 3)
    assert metadata["embedding_model"] == "fake-embedding-model"
    assert metadata["dimensions"] == 3
    assert metadata["chunk_count"] == len(chunks)
