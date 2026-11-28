import math
from functools import lru_cache
from typing import Any

from sentence_transformers import CrossEncoder

from backend.config import settings
from backend.processing.device import resolve_device


class Reranker:
    def __init__(self, model_name: str = settings.rerank_model):
        self.device = resolve_device()
        try:
            self.model = CrossEncoder(
                model_name,
                device=self.device,
                local_files_only=True,
            )
        except Exception:
            self.model = CrossEncoder(model_name, device=self.device)

    def rerank(self, question: str, results: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not results:
            return []

        pairs = [(question, result["text"]) for result in results]
        raw_scores = self.model.predict(pairs)

        reranked = []
        for result, raw_score in zip(results, raw_scores):
            item = dict(result)
            item["rerank_raw_score"] = float(raw_score)
            item["rerank_score"] = sigmoid(float(raw_score))
            reranked.append(item)

        return sorted(reranked, key=lambda item: item["rerank_score"], reverse=True)


def sigmoid(value: float) -> float:
    return 1 / (1 + math.exp(-value))


@lru_cache(maxsize=1)
def get_reranker() -> Reranker:
    return Reranker()


if __name__ == "__main__":
    from backend.store.vector_store import VectorStore

    question = "What accuracy did the model achieve?"
    reranker = get_reranker()
    retrieved = VectorStore().query(question, top_k=5)
    reranked = reranker.rerank(question, retrieved)

    print(f"Question: {question}")
    print(f"Reranker device: {reranker.device}\n")
    for index, result in enumerate(reranked, start=1):
        metadata = result["metadata"]
        preview = result["text"][:180].replace("\n", " ")
        print(
            f"{index}. score={result['rerank_score']:.3f} "
            f"raw={result['rerank_raw_score']:.3f} "
            f"distance={result['distance']:.4f} "
            f"{metadata['source_file']} page {metadata.get('page', '')}\n"
            f"{preview}\n"
        )
