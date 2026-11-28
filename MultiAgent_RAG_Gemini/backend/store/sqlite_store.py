"""Pure-Python fallback store: SQLite rows plus numpy cosine search.

Used when ChromaDB's native module cannot load (for example a Windows
Application Control / Smart App Control policy blocking its DLL).
"""

import json
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np

from backend.processing.embedder import LocalEmbedder


class SqliteBackend:
    def __init__(self, persist_dir: str, collection_name: str, embedder: LocalEmbedder):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        self.path = self.persist_dir / "local_store.sqlite3"
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=15)
        connection.execute("PRAGMA journal_mode=WAL")
        return connection

    def _init_schema(self) -> None:
        with self._connect() as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS chunks ("
                "  collection TEXT NOT NULL,"
                "  id TEXT NOT NULL,"
                "  text TEXT NOT NULL,"
                "  metadata TEXT NOT NULL,"
                "  embedding BLOB NOT NULL,"
                "  PRIMARY KEY (collection, id)"
                ")"
            )

    def upsert(self, ids, texts, embeddings, metadatas) -> None:
        rows = [
            (
                self.collection_name,
                chunk_id,
                text,
                json.dumps(metadata or {}),
                np.asarray(embedding, dtype=np.float32).tobytes(),
            )
            for chunk_id, text, embedding, metadata in zip(ids, texts, embeddings, metadatas)
        ]
        with self._connect() as connection:
            connection.executemany(
                "INSERT OR REPLACE INTO chunks (collection, id, text, metadata, embedding) "
                "VALUES (?, ?, ?, ?, ?)",
                rows,
            )

    def _rows(self) -> list[sqlite3.Row]:
        connection = self._connect()
        connection.row_factory = sqlite3.Row
        try:
            return connection.execute(
                "SELECT id, text, metadata, embedding FROM chunks WHERE collection = ?",
                (self.collection_name,),
            ).fetchall()
        finally:
            connection.close()

    def query(self, embedding: list[float], top_k: int) -> list[dict[str, Any]]:
        rows = self._rows()
        if not rows:
            return []

        matrix = np.stack([np.frombuffer(row["embedding"], dtype=np.float32) for row in rows])
        query_vector = np.asarray(embedding, dtype=np.float32)

        norms = np.linalg.norm(matrix, axis=1) * np.linalg.norm(query_vector)
        similarities = np.divide(
            matrix @ query_vector,
            norms,
            out=np.zeros(len(rows), dtype=np.float32),
            where=norms != 0,
        )

        order = np.argsort(-similarities)[:top_k]
        return [
            {
                "text": rows[index]["text"],
                "metadata": json.loads(rows[index]["metadata"] or "{}"),
                "distance": float(1.0 - similarities[index]),
            }
            for index in order
        ]

    def count(self) -> int:
        connection = self._connect()
        try:
            return int(
                connection.execute(
                    "SELECT COUNT(*) FROM chunks WHERE collection = ?",
                    (self.collection_name,),
                ).fetchone()[0]
            )
        finally:
            connection.close()

    def sources(self) -> list[dict[str, Any]]:
        counts: dict[str, dict[str, Any]] = {}
        for row in self._rows():
            metadata = json.loads(row["metadata"] or "{}")
            name = metadata.get("source_file") or "unknown"
            entry = counts.setdefault(
                name,
                {"source_file": name, "modality": metadata.get("modality", ""), "chunks": 0},
            )
            entry["chunks"] += 1

        return sorted(counts.values(), key=lambda item: item["source_file"])

    def reset(self) -> None:
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM chunks WHERE collection = ?",
                (self.collection_name,),
            )

    def describe(self) -> str:
        return "SQLite fallback"
