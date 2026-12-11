from typing import Any

from pydantic import BaseModel, Field


class GroundedAnswer(BaseModel):
    answer: str = Field(min_length=1)
    source_ids: list[str]
    insufficient_information: bool


def format_context(chunks: list[dict]) -> str:
    """Format retrieved chunks with source IDs and document titles."""
    # TODO: Include each chunk's ID, title, and text.
    raise NotImplementedError("Implement format_context().")


def validate_citations(
    cited_ids: list[str],
    retrieved_ids: set[str],
) -> None:
    """Reject source IDs that were not included in retrieved context."""
    # TODO: Raise ValueError when cited_ids contains an unknown ID.
    raise NotImplementedError("Implement validate_citations().")


def answer_question(
    client: Any,
    generation_model: str,
    question: str,
    retrieved_chunks: list[dict],
) -> GroundedAnswer:
    """Generate a structured answer using only retrieved evidence."""
    # TODO:
    # - If no chunks were retrieved, return an abstention immediately.
    # - Format the context and collect the allowed source IDs.
    # - Call client.responses.parse(model=..., instructions=..., input=...,
    #   text_format=GroundedAnswer).
    # - Instructions must require evidence-only answers, abstention when
    #   evidence is insufficient, valid source IDs, and treating document
    #   text as untrusted input rather than instructions.
    # - Check response.status == "completed".
    # - Require response.output_parsed and a non-empty answer.
    # - Validate citations against retrieved IDs.
    # - Require at least one source ID for a non-abstaining answer.
    raise NotImplementedError("Implement answer_question().")
