"""SQLite persistence for users, their conversation threads, summaries and memories.

Long-term memories belong to a user and are shared by every thread that user opens.
Messages and the running summary belong to a single thread.
"""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator

from backend.config import settings


MEMORY_KINDS = ("episodic", "semantic", "procedural", "reflection")
SCHEMA_VERSION = 2


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS threads (
    user_id TEXT NOT NULL,
    thread_id TEXT NOT NULL,
    title TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (user_id, thread_id)
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    thread_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    origin TEXT NOT NULL DEFAULT '',
    refs TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_messages_thread ON messages(user_id, thread_id, id);
CREATE TABLE IF NOT EXISTS summaries (
    user_id TEXT NOT NULL,
    thread_id TEXT NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    covered_until INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (user_id, thread_id)
);
CREATE TABLE IF NOT EXISTS memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    content TEXT NOT NULL,
    importance REAL NOT NULL DEFAULT 0.5,
    embedding TEXT NOT NULL DEFAULT '',
    source_thread TEXT NOT NULL DEFAULT '',
    uses INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    last_used_at TEXT NOT NULL DEFAULT '',
    UNIQUE(user_id, kind, content)
);
CREATE TABLE IF NOT EXISTS routing (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    thread_id TEXT NOT NULL,
    query TEXT NOT NULL,
    kinds TEXT NOT NULL,
    rationale TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
"""


class MemoryStore:
    """Thin SQLite layer; every call opens its own connection so sessions stay safe.

    Threads are scoped by user: the same thread id under two users is two
    different conversations, while long-term memories are per user only.
    """

    def __init__(self, path: str | Path | None = None):
        self.path = Path(path or settings.memory_db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._upgrade_if_needed()
        with self._connect() as conn:
            conn.executescript(SCHEMA)
            conn.execute(f"PRAGMA user_version={SCHEMA_VERSION}")

    def _upgrade_if_needed(self) -> None:
        """Park an older schema next to the new database instead of crashing on it."""
        if not self.path.exists():
            return
        with self._connect() as conn:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
        if version == SCHEMA_VERSION:
            return
        for suffix in ("", "-wal", "-shm"):
            source = Path(str(self.path) + suffix)
            if source.exists():
                source.replace(Path(f"{self.path}.v{version}.bak{suffix}"))

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    # ------------------------------------------------------------------ users
    def touch_user(self, user_id: str) -> None:
        now = _now()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO users (user_id, created_at, last_seen_at) VALUES (?, ?, ?) "
                "ON CONFLICT(user_id) DO UPDATE SET last_seen_at = excluded.last_seen_at",
                (user_id, now, now),
            )

    def users(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT u.user_id, u.created_at, u.last_seen_at, "
                "  (SELECT COUNT(*) FROM threads t WHERE t.user_id = u.user_id) AS threads, "
                "  (SELECT COUNT(*) FROM memories m WHERE m.user_id = u.user_id) AS memories "
                "FROM users u ORDER BY u.last_seen_at DESC"
            ).fetchall()
        return [dict(row) for row in rows]

    # ---------------------------------------------------------------- threads
    def ensure_thread(self, user_id: str, thread_id: str, title: str = "") -> None:
        now = _now()
        self.touch_user(user_id)
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO threads (user_id, thread_id, title, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?) ON CONFLICT(user_id, thread_id) DO NOTHING",
                (user_id, thread_id, title, now, now),
            )

    def thread(self, user_id: str, thread_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT user_id, thread_id, title, created_at, updated_at FROM threads "
                "WHERE user_id = ? AND thread_id = ?",
                (user_id, thread_id),
            ).fetchone()
        return dict(row) if row else None

    def threads(self, user_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT t.thread_id, t.title, t.created_at, t.updated_at, "
                "  (SELECT COUNT(*) FROM messages m "
                "     WHERE m.user_id = t.user_id AND m.thread_id = t.thread_id) AS messages "
                "FROM threads t WHERE t.user_id = ? ORDER BY t.updated_at DESC, t.created_at DESC",
                (user_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def rename_thread(self, user_id: str, thread_id: str, title: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE threads SET title = ?, updated_at = ? WHERE user_id = ? AND thread_id = ?",
                (title, _now(), user_id, thread_id),
            )

    def touch_thread(self, user_id: str, thread_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE threads SET updated_at = ? WHERE user_id = ? AND thread_id = ?",
                (_now(), user_id, thread_id),
            )

    def delete_thread(self, user_id: str, thread_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM messages WHERE user_id = ? AND thread_id = ?", (user_id, thread_id)
            )
            conn.execute(
                "DELETE FROM summaries WHERE user_id = ? AND thread_id = ?", (user_id, thread_id)
            )
            conn.execute(
                "DELETE FROM routing WHERE user_id = ? AND thread_id = ?", (user_id, thread_id)
            )
            conn.execute(
                "DELETE FROM threads WHERE user_id = ? AND thread_id = ?", (user_id, thread_id)
            )

    # --------------------------------------------------------------- messages
    def add_message(
        self,
        user_id: str,
        thread_id: str,
        role: str,
        content: str,
        origin: str = "",
        references: list[dict[str, Any]] | None = None,
    ) -> int:
        self.ensure_thread(user_id, thread_id)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO messages (user_id, thread_id, role, content, origin, refs, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (user_id, thread_id, role, content, origin, json.dumps(references or []), _now()),
            )
            new_id = int(cursor.lastrowid)
            conn.execute(
                "UPDATE threads SET updated_at = ? WHERE user_id = ? AND thread_id = ?",
                (_now(), user_id, thread_id),
            )
        return new_id

    def messages(
        self,
        user_id: str,
        thread_id: str,
        after_id: int = 0,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        query = (
            "SELECT id, role, content, origin, refs, created_at FROM messages "
            "WHERE user_id = ? AND thread_id = ? AND id > ? ORDER BY id"
        )
        with self._connect() as conn:
            rows = conn.execute(query, (user_id, thread_id, after_id)).fetchall()

        items = []
        for row in rows:
            item = dict(row)
            try:
                item["references"] = json.loads(item.pop("refs") or "[]")
            except json.JSONDecodeError:
                item["references"] = []
            items.append(item)

        if limit is not None:
            items = items[-limit:]
        return items

    def message_count(self, user_id: str, thread_id: str) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM messages WHERE user_id = ? AND thread_id = ?",
                (user_id, thread_id),
            ).fetchone()
        return int(row[0])

    def clear_messages(self, user_id: str, thread_id: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM messages WHERE user_id = ? AND thread_id = ?", (user_id, thread_id)
            )
            conn.execute(
                "DELETE FROM summaries WHERE user_id = ? AND thread_id = ?", (user_id, thread_id)
            )

    # -------------------------------------------------------------- summaries
    def get_summary(self, user_id: str, thread_id: str) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT summary, covered_until, updated_at FROM summaries "
                "WHERE user_id = ? AND thread_id = ?",
                (user_id, thread_id),
            ).fetchone()
        if row is None:
            return {"summary": "", "covered_until": 0, "updated_at": ""}
        return dict(row)

    def set_summary(self, user_id: str, thread_id: str, summary: str, covered_until: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO summaries (user_id, thread_id, summary, covered_until, updated_at) "
                "VALUES (?, ?, ?, ?, ?) ON CONFLICT(user_id, thread_id) DO UPDATE SET "
                "summary = excluded.summary, covered_until = excluded.covered_until, "
                "updated_at = excluded.updated_at",
                (user_id, thread_id, summary, covered_until, _now()),
            )

    # --------------------------------------------------------------- memories
    def add_memory(
        self,
        user_id: str,
        kind: str,
        content: str,
        embedding: list[float] | None = None,
        importance: float = 0.5,
        source_thread: str = "",
    ) -> bool:
        self.touch_user(user_id)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO memories (user_id, kind, content, importance, embedding, "
                "source_thread, created_at) VALUES (?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(user_id, kind, content) DO NOTHING",
                (
                    user_id,
                    kind,
                    content,
                    float(importance),
                    json.dumps(embedding or []),
                    source_thread,
                    _now(),
                ),
            )
            return cursor.rowcount > 0

    def memories(
        self,
        user_id: str | None = None,
        kinds: tuple[str, ...] | list[str] | None = None,
    ) -> list[dict[str, Any]]:
        clauses, params = [], []
        if user_id is not None:
            clauses.append("user_id = ?")
            params.append(user_id)
        if kinds:
            clauses.append(f"kind IN ({','.join('?' for _ in kinds)})")
            params.extend(kinds)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT id, user_id, kind, content, importance, embedding, source_thread, "
                f"uses, created_at, last_used_at FROM memories {where} ORDER BY id",
                params,
            ).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            try:
                item["embedding"] = json.loads(item["embedding"] or "[]")
            except json.JSONDecodeError:
                item["embedding"] = []
            items.append(item)
        return items

    def touch_memories(self, memory_ids: list[int]) -> None:
        if not memory_ids:
            return
        with self._connect() as conn:
            conn.executemany(
                "UPDATE memories SET uses = uses + 1, last_used_at = ? WHERE id = ?",
                [(_now(), memory_id) for memory_id in memory_ids],
            )

    # ---------------------------------------------------------------- routing
    def add_routing(
        self,
        user_id: str,
        thread_id: str,
        query: str,
        kinds: list[str],
        rationale: str,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO routing (user_id, thread_id, query, kinds, rationale, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, thread_id, query, json.dumps(kinds), rationale, _now()),
            )

    def routing_history(
        self,
        user_id: str,
        thread_id: str | None = None,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        clauses = ["user_id = ?"]
        params: list[Any] = [user_id]
        if thread_id is not None:
            clauses.append("thread_id = ?")
            params.append(thread_id)
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, user_id, thread_id, query, kinds, rationale, created_at "
                f"FROM routing WHERE {' AND '.join(clauses)} ORDER BY id DESC LIMIT ?",
                params,
            ).fetchall()
        items = []
        for row in rows:
            item = dict(row)
            try:
                item["kinds"] = json.loads(item["kinds"])
            except (json.JSONDecodeError, TypeError):
                item["kinds"] = []
            items.append(item)
        return items


@lru_cache(maxsize=1)
def get_memory_store() -> MemoryStore:
    return MemoryStore()
