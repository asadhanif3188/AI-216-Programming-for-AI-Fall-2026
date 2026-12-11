import json
from types import SimpleNamespace

import numpy as np
import pytest

from app.retrieval import cosine_scores, load_index, retrieve


class FakeEmbeddings:
    def create(self, model, input, encoding_format):
        return SimpleNamespace(
            data=[SimpleNamespace(index=0, embedding=[1.0, 0.0])]
        )


class FakeClient:
    def __init__(self):
        self.embeddings = FakeEmbeddings()


def test_cosine_scores_ranks_aligned_vectors():
    scores = cosine_scores(
        [1.0, 0.0],
        np.asarray([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0]]),
    )
    assert np.allclose(scores, [1.0, 0.0, -1.0])


def test_cosine_scores_rejects_zero_query_and_dimension_mismatch():
    with pytest.raises(ValueError):
        cosine_scores([0.0, 0.0], np.asarray([[1.0, 0.0]]))
    with pytest.raises(ValueError):
        cosine_scores([1.0, 0.0], np.asarray([[1.0, 0.0, 0.0]]))


def test_retrieve_returns_top_k_with_scores():
    chunks = [
        {"chunk_id": "a-0000", "text": "A"},
        {"chunk_id": "b-0000", "text": "B"},
    ]
    matrix = np.asarray([[1.0, 0.0], [0.0, 1.0]])

    results = retrieve(
        FakeClient(), "question", chunks, matrix,
        embedding_model="fake-model", top_k=1,
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == "a-0000"
    assert results[0]["score"] == pytest.approx(1.0)


def test_load_index_rejects_embedding_model_mismatch(tmp_path):
    (tmp_path / "metadata.json").write_text(
        json.dumps({
            "embedding_model": "model-a",
            "dimensions": 2,
            "chunk_count": 1,
        }),
        encoding="utf-8",
    )
    (tmp_path / "chunks.json").write_text(
        json.dumps([{"chunk_id": "a-0000"}]),
        encoding="utf-8",
    )
    np.save(tmp_path / "vectors.npy", np.asarray([[1.0, 0.0]]))

    with pytest.raises(ValueError):
        load_index(tmp_path, expected_embedding_model="model-b")
