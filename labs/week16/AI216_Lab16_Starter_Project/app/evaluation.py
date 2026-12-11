def precision_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """Fraction of the top-k results that are relevant."""
    # TODO: Validate k > 0. Follow the lecture definition: relevant in top k / k.
    raise NotImplementedError("Implement precision_at_k().")


def recall_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """Fraction of all known relevant IDs found in the top k."""
    # TODO: Validate k > 0. Return 0.0 when relevant_ids is empty.
    raise NotImplementedError("Implement recall_at_k().")


def hit_rate_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """Return 1.0 if any relevant item appears in the top k, else 0.0."""
    # TODO: Validate k > 0.
    raise NotImplementedError("Implement hit_rate_at_k().")


def reciprocal_rank(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int | None = None,
) -> float:
    """Return reciprocal rank of the first relevant result."""
    # TODO: Return 0.0 when no relevant result is found in the selected range.
    raise NotImplementedError("Implement reciprocal_rank().")


def mean_reciprocal_rank(
    ranked_lists: list[list[str]],
    relevant_sets: list[set[str]],
    k: int | None = None,
) -> float:
    """Average reciprocal rank across aligned query result lists."""
    # TODO: Validate equal list lengths; return 0.0 for an empty evaluation set.
    raise NotImplementedError("Implement mean_reciprocal_rank().")
