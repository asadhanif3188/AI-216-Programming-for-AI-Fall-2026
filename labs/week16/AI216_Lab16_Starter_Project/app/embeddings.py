from typing import Any


def embed_texts(
    client: Any,
    texts: list[str],
    model: str,
    batch_size: int = 64,
) -> list[list[float]]:
    """Embed text batches and preserve the provider's input ordering."""
    # TODO:
    # 1. Validate batch_size > 0.
    # 2. Return [] for an empty list.
    # 3. Reject blank strings.
    # 4. Call client.embeddings.create(model=model, input=batch,
    #    encoding_format="float") for each batch.
    # 5. Sort response.data by item.index before collecting embeddings.
    # 6. Check that the response count equals the batch size.
    # 7. Return vectors in exactly the same order as texts.
    raise NotImplementedError("Implement embed_texts().")
