from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.config import Settings
from app.indexing import build_index


def main() -> None:
    load_dotenv()
    settings = Settings.from_environment()
    client = OpenAI(api_key=settings.api_key, timeout=30.0, max_retries=2)

    project_directory = Path(__file__).resolve().parent
    build_index(
        client=client,
        documents_directory=project_directory / "data" / "documents",
        index_directory=project_directory / "data" / "index",
        embedding_model=settings.embedding_model,
    )
    print("Document index created successfully.")


if __name__ == "__main__":
    main()
