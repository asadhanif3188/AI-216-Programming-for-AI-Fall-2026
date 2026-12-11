from types import SimpleNamespace

import pytest

from app.answering import GroundedAnswer, answer_question, format_context, validate_citations


def sample_chunk():
    return {
        "chunk_id": "wifi-guide-0000",
        "title": "Wifi Guide",
        "text": "Students should select ExampleCampus-Student.",
    }


class FakeResponses:
    def __init__(self, parsed):
        self.parsed = parsed
        self.kwargs = None
        self.calls = 0

    def parse(self, **kwargs):
        self.calls += 1
        self.kwargs = kwargs
        return SimpleNamespace(status="completed", output_parsed=self.parsed)


class FakeClient:
    def __init__(self, parsed):
        self.responses = FakeResponses(parsed)


def test_format_context_includes_source_and_title():
    context = format_context([sample_chunk()])
    assert "wifi-guide-0000" in context
    assert "Wifi Guide" in context
    assert "ExampleCampus-Student" in context


def test_validate_citations_rejects_unknown_ids():
    with pytest.raises(ValueError):
        validate_citations(["not-retrieved"], {"wifi-guide-0000"})


def test_no_retrieved_chunks_abstains_without_calling_client():
    parsed = GroundedAnswer(
        answer="unused",
        source_ids=[],
        insufficient_information=False,
    )
    client = FakeClient(parsed)

    result = answer_question(client, "generation-model", "question", [])

    assert result.insufficient_information is True
    assert result.source_ids == []
    assert client.responses.calls == 0


def test_answer_question_uses_retrieved_sources_and_untrusted_text_rule():
    parsed = GroundedAnswer(
        answer="Select ExampleCampus-Student.",
        source_ids=["wifi-guide-0000"],
        insufficient_information=False,
    )
    client = FakeClient(parsed)

    result = answer_question(
        client,
        "generation-model",
        "Which network should students select?",
        [sample_chunk()],
    )

    assert result.source_ids == ["wifi-guide-0000"]
    assert client.responses.calls == 1
    assert "untrusted" in client.responses.kwargs["instructions"].lower()
    assert client.responses.kwargs["text_format"] is GroundedAnswer


def test_answer_question_rejects_model_citation_not_retrieved():
    parsed = GroundedAnswer(
        answer="A claim.",
        source_ids=["other-guide-0000"],
        insufficient_information=False,
    )
    client = FakeClient(parsed)

    with pytest.raises(ValueError):
        answer_question(
            client, "generation-model", "question", [sample_chunk()]
        )
