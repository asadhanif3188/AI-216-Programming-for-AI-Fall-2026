import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    api_key: str
    generation_model: str
    embedding_model: str
    minimum_score: float | None = None

    @classmethod
    def from_environment(cls) -> "Settings":
        load_dotenv()

        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        generation_model = os.getenv("OPENAI_MODEL", "").strip()
        embedding_model = os.getenv("OPENAI_EMBEDDING_MODEL", "").strip()

        if not api_key:
            raise ValueError("OPENAI_API_KEY is not configured.")
        if not generation_model:
            raise ValueError("OPENAI_MODEL is not configured.")
        if not embedding_model:
            raise ValueError("OPENAI_EMBEDDING_MODEL is not configured.")

        raw_threshold = os.getenv("RAG_MIN_SCORE")
        minimum_score = None
        if raw_threshold:
            try:
                minimum_score = float(raw_threshold)
            except ValueError as exc:
                raise ValueError("RAG_MIN_SCORE must be numeric.") from exc
            if not -1.0 <= minimum_score <= 1.0:
                raise ValueError("RAG_MIN_SCORE must be between -1 and 1.")

        return cls(
            api_key=api_key,
            generation_model=generation_model,
            embedding_model=embedding_model,
            minimum_score=minimum_score,
        )
