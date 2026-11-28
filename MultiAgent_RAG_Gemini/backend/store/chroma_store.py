"""ChromaDB-backed storage. Imported lazily so a blocked native DLL cannot break the app."""

from typing import Any

import chromadb
from chromadb.errors import NotFoundError

from backend.processing.embedder import LocalEmbedder


class ChromaBackend:
    def __init__(self, persist_dir: str, collection_name: str, embedder: LocalEmbedder):
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def _with_collection(self, operation):
        """Run an operation, reopening the collection if another session reset it.

        Streamlit keeps one store per browser session, so a reset (or ingest) in one
        tab deletes the collection other tabs are still holding.
        """
        try:
            return operation(self.collection)
        except NotFoundError:
            self.collection = self.client.get_or_create_collection(name=self.collection_name)
            return operation(self.collection)

    def upsert(self, ids, texts, embeddings, metadatas) -> None:
        self._with_collection(
            lambda collection: collection.upsert(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
            )
        )

    def query(self, embedding: list[float], top_k: int) -> list[dict[str, Any]]:
        result = self._with_collection(
            lambda collection: collection.query(
                query_embeddings=[embedding],
                n_results=top_k,
                include=["documents", "metadatas", "distances"],
            )
        )

        documents = result["documents"][0]
        metadatas = result["metadatas"][0]
        distances = result["distances"][0]

        return [
            {"text": document, "metadata": metadata, "distance": distance}
            for document, metadata, distance in zip(documents, metadatas, distances)
        ]

    def count(self) -> int:
        return self._with_collection(lambda collection: collection.count())

    def sources(self) -> list[dict[str, Any]]:
        metadatas = self._with_collection(
            lambda collection: collection.get(include=["metadatas"])
        )["metadatas"] or []

        counts: dict[str, dict[str, Any]] = {}
        for metadata in metadatas:
            name = metadata.get("source_file") or "unknown"
            entry = counts.setdefault(
                name,
                {"source_file": name, "modality": metadata.get("modality", ""), "chunks": 0},
            )
            entry["chunks"] += 1

        return sorted(counts.values(), key=lambda item: item["source_file"])

    def reset(self) -> None:
        try:
            self.client.delete_collection(name=self.collection_name)
        except NotFoundError:
            pass
        self.collection = self.client.get_or_create_collection(name=self.collection_name)

    def describe(self) -> str:
        return "ChromaDB"
