from types import SimpleNamespace

import pytest

from app.embeddings import embed_texts


class FakeEmbeddings:
    def __init__(self):
        self.calls = []

    def create(self, model, input, encoding_format):
        self.calls.append((model, list(input), encoding_format))
        # Return reverse order to ensure the implementation sorts by index.
        data = [
            SimpleNamespace(index=i, embedding=[float(i + 1), float(i + 2)])
            for i in reversed(range(len(input)))
        ]
        return SimpleNamespace(data=data)


class FakeClient:
    def __init__(self):
        self.embeddings = FakeEmbeddings()


def test_embed_texts_preserves_order_and_batches():
    client = FakeClient()
    vectors = embed_texts(
        client,
        ["first", "second", "third"],
        model="test-embedding-model",
        batch_size=2,
    )

    assert len(client.embeddings.calls) == 2
    assert vectors == [[1.0, 2.0], [2.0, 3.0], [1.0, 2.0]]
    assert client.embeddings.calls[0][1] == ["first", "second"]
    assert client.embeddings.calls[1][1] == ["third"]


def test_embed_texts_returns_empty_list_without_api_call():
    client = FakeClient()
    assert embed_texts(client, [], "test-model") == []
    assert client.embeddings.calls == []


def test_embed_texts_rejects_invalid_batch_size():
    with pytest.raises(ValueError):
        embed_texts(FakeClient(), ["hello"], "test-model", batch_size=0)


def test_embed_texts_rejects_blank_input():
    with pytest.raises(ValueError):
        embed_texts(FakeClient(), ["hello", "  "], "test-model")
