import sys
from functools import lru_cache
from typing import Any

from backend.config import settings
from backend.processing.embedder import LocalEmbedder, get_embedder
from backend.store.metadata import METADATA_KEYS, metadata_from_chunk


class VectorStore:
    """Vector storage with a ChromaDB backend and a pure-Python SQLite fallback.

    ChromaDB ships a native module; where an Application Control policy blocks it
    the store silently switches to exact cosine search over the same embedder.
    """

    def __init__(
        self,
        persist_dir: str | None = None,
        collection_name: str | None = None,
        embedder: LocalEmbedder | None = None,
    ):
        self.persist_dir = persist_dir or settings.chroma_persist_dir
        self.collection_name = collection_name or settings.chroma_collection_name
        self.embedder = embedder or get_embedder()
        self.backend = self._build_backend()

    def _build_backend(self):
        try:
            from backend.store.chroma_store import ChromaBackend

            return ChromaBackend(self.persist_dir, self.collection_name, self.embedder)
        except Exception as exc:
            print(
                f"[vector-store] ChromaDB unavailable ({type(exc).__name__}: {exc}); "
                "using the local SQLite store instead.",
                file=sys.stderr,
            )
            from backend.store.sqlite_store import SqliteBackend

            return SqliteBackend(self.persist_dir, self.collection_name, self.embedder)

    @property
    def engine(self) -> str:
        return self.backend.describe()

    def add_chunks(self, chunks: list[dict[str, Any]]) -> None:
        if not chunks:
            return

        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedder.embed_texts(texts)
        ids = [chunk["chunk_id"] for chunk in chunks]
        metadatas = [self._metadata_from_chunk(chunk) for chunk in chunks]
        self.backend.upsert(ids, texts, embeddings, metadatas)

    def query(self, query: str, top_k: int = settings.top_k) -> list[dict[str, Any]]:
        query_embedding = self.embedder.embed_query(query)
        return self.backend.query(query_embedding, top_k)

    def count(self) -> int:
        return self.backend.count()

    def sources(self) -> list[dict[str, Any]]:
        return self.backend.sources()

    def reset(self) -> None:
        self.backend.reset()

    _metadata_from_chunk = staticmethod(metadata_from_chunk)


@lru_cache(maxsize=1)
def get_vector_store() -> VectorStore:
    return VectorStore()


__all__ = ["METADATA_KEYS", "VectorStore", "get_vector_store"]
