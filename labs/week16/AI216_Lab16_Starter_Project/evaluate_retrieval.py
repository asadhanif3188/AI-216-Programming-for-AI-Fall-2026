import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.config import Settings
from app.evaluation import (
    hit_rate_at_k,
    mean_reciprocal_rank,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)
from app.retrieval import load_index, retrieve


def main() -> None:
    load_dotenv()
    settings = Settings.from_environment()
    client = OpenAI(api_key=settings.api_key, timeout=30.0, max_retries=2)

    project_directory = Path(__file__).resolve().parent
    chunks, matrix = load_index(
        project_directory / "data" / "index",
        settings.embedding_model,
    )
    cases = json.loads(
        (project_directory / "data" / "evaluation_questions.json").read_text(
            encoding="utf-8"
        )
    )

    ranked_lists = []
    relevant_sets = []
    precisions = []
    recalls = []
    hits = []

    for case in cases:
        results = retrieve(
            client=client,
            question=case["question"],
            chunks=chunks,
            matrix=matrix,
            embedding_model=settings.embedding_model,
            top_k=3,
            minimum_score=settings.minimum_score,
        )
        retrieved_ids = [item["chunk_id"] for item in results]
        relevant_ids = set(case["relevant_chunk_ids"])

        print(f"\nQuestion: {case['question']}")
        print("Retrieved:", retrieved_ids)
        print("Answerable:", case["answerable"])

        if relevant_ids:
            ranked_lists.append(retrieved_ids)
            relevant_sets.append(relevant_ids)
            p = precision_at_k(retrieved_ids, relevant_ids, 3)
            r = recall_at_k(retrieved_ids, relevant_ids, 3)
            h = hit_rate_at_k(retrieved_ids, relevant_ids, 3)
            rr = reciprocal_rank(retrieved_ids, relevant_ids, 3)
            precisions.append(p)
            recalls.append(r)
            hits.append(h)
            print(
                f"Precision@3={p:.3f} Recall@3={r:.3f} "
                f"HitRate@3={h:.3f} RR={rr:.3f}"
            )
        else:
            print("No labeled supporting chunk; inspect whether the answer abstains.")

    if ranked_lists:
        print("\nAggregate retrieval metrics (answerable cases only):")
        print(f"Mean Precision@3: {sum(precisions) / len(precisions):.3f}")
        print(f"Mean Recall@3:    {sum(recalls) / len(recalls):.3f}")
        print(f"Mean HitRate@3:   {sum(hits) / len(hits):.3f}")
        print(
            f"MRR@3:            "
            f"{mean_reciprocal_rank(ranked_lists, relevant_sets, 3):.3f}"
        )


if __name__ == "__main__":
    main()
