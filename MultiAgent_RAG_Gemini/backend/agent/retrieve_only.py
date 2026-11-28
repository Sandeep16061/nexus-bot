from backend.config import settings
from backend.store.vector_store import VectorStore


def retrieve(question: str, top_k: int = settings.top_k) -> list[dict]:
    store = VectorStore()
    return store.query(question, top_k=top_k)


if __name__ == "__main__":
    results = retrieve("What is this document about?", top_k=3)
    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]
        preview = result["text"][:220].replace("\n", " ")
        print(
            f"{index}. {metadata['source_file']} page {metadata.get('page', '')} "
            f"distance={result['distance']:.4f}\n{preview}\n"
        )
