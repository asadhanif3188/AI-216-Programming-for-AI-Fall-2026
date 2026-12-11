from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.answering import answer_question
from app.config import Settings
from app.retrieval import load_index, retrieve


def main() -> None:
    load_dotenv()
    settings = Settings.from_environment()
    client = OpenAI(api_key=settings.api_key, timeout=30.0, max_retries=2)

    project_directory = Path(__file__).resolve().parent
    chunks, matrix = load_index(
        index_directory=project_directory / "data" / "index",
        expected_embedding_model=settings.embedding_model,
    )

    question = input("Ask a question about the documents: ").strip()
    retrieved = retrieve(
        client=client,
        question=question,
        chunks=chunks,
        matrix=matrix,
        embedding_model=settings.embedding_model,
        top_k=3,
        minimum_score=settings.minimum_score,
    )

    result = answer_question(
        client=client,
        generation_model=settings.generation_model,
        question=question,
        retrieved_chunks=retrieved,
    )

    print("\nAnswer:")
    print(result.answer)
    print("\nSources:")
    for source_id in result.source_ids:
        print("-", source_id)
    print("\nInsufficient information:", result.insufficient_information)


if __name__ == "__main__":
    main()
