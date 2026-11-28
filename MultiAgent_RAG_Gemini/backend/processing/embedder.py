from functools import lru_cache

from sentence_transformers import SentenceTransformer

from backend.config import settings
from backend.processing.device import resolve_device


class LocalEmbedder:
    """Small wrapper around sentence-transformers so the rest of the app stays model-agnostic."""

    def __init__(self, model_name: str = settings.embedding_model):
        self.device = resolve_device()
        try:
            self.model = SentenceTransformer(
                model_name,
                device=self.device,
                local_files_only=True,
            )
        except Exception:
            self.model = SentenceTransformer(model_name, device=self.device)

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return self.model.encode(texts, normalize_embeddings=True).tolist()

    def embed_query(self, query: str) -> list[float]:
        return self.embed_texts([query])[0]


@lru_cache(maxsize=1)
def get_embedder() -> LocalEmbedder:
    return LocalEmbedder()
