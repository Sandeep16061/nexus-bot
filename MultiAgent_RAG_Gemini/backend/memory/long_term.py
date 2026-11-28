"""Long-term memory: episodic, semantic, procedural and self-reflection entries.

A small router decides which memory kinds a question should consult before retrieval.
"""

import json
import math
import re
from typing import Any, Callable

from backend.config import settings
from backend.llm.providers import extract_memory_items
from backend.memory.store import MEMORY_KINDS, MemoryStore


ROUTING_HINTS: dict[str, tuple[str, ...]] = {
    "episodic": ("earlier", "previous", "before", "last time", "we discussed", "you said", "history"),
    "semantic": ("my ", "our ", "what is", "who is", "remember", "prefer", "budget", "amount", "total", "name"),
    "procedural": ("how do i", "how to", "steps", "workflow", "process", "procedure", "run the", "set up", "setup", "ingest"),
    "reflection": ("mistake", "wrong", "incorrect", "why did you", "improve", "better answer", "last answer"),
}

BASE_KINDS = ("semantic", "episodic")


def route_memory(query: str) -> dict[str, Any]:
    """Pick which memory kinds to consult, and explain why."""
    lowered = query.lower()
    matched: dict[str, list[str]] = {}
    for kind, hints in ROUTING_HINTS.items():
        found = [hint for hint in hints if hint in lowered]
        if found:
            matched[kind] = found

    selected = set(BASE_KINDS) | set(matched)
    kinds = [kind for kind in MEMORY_KINDS if kind in selected]

    reasons = [f"always {kind}" for kind in BASE_KINDS]
    for kind, hints in matched.items():
        reasons.append(f"{kind} via {', '.join(repr(h) for h in hints[:2])}")

    return {
        "kinds": kinds,
        "rationale": "; ".join(reasons),
    }


def parse_memory_items(raw: str) -> list[dict[str, Any]]:
    """Parse the model's JSON array, tolerating prose or code fences around it."""
    if not raw:
        return []

    start, end = raw.find("["), raw.rfind("]")
    if start == -1 or end <= start:
        return []

    try:
        parsed = json.loads(raw[start : end + 1])
    except json.JSONDecodeError:
        return []

    items: list[dict[str, Any]] = []
    for entry in parsed if isinstance(parsed, list) else []:
        if not isinstance(entry, dict):
            continue
        kind = str(entry.get("kind", "")).strip().lower()
        content = str(entry.get("content", "")).strip()
        if kind not in MEMORY_KINDS or not content:
            continue
        try:
            importance = float(entry.get("importance", 0.5))
        except (TypeError, ValueError):
            importance = 0.5
        items.append({
            "kind": kind,
            "content": content[:500],
            "importance": min(max(importance, 0.0), 1.0),
        })
    return items


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if not norm_a or not norm_b:
        return 0.0
    return dot / (norm_a * norm_b)


def _overlap(query: str, content: str) -> float:
    tokens = {token for token in re.findall(r"[a-z0-9]+", query.lower()) if len(token) > 2}
    if not tokens:
        return 0.0
    haystack = content.lower()
    return sum(1 for token in tokens if token in haystack) / len(tokens)


class LongTermMemory:
    """Writes typed memories after each turn and retrieves them for the next one."""

    def __init__(
        self,
        store: MemoryStore,
        embedder: Any | None = None,
        extractor: Callable[[str, str, str], str] | None = None,
    ):
        self.store = store
        self._embedder = embedder
        self._extract = extractor or extract_memory_items

    @property
    def embedder(self):
        if self._embedder is None:
            from backend.processing.embedder import get_embedder

            self._embedder = get_embedder()
        return self._embedder

    def _embed(self, text: str) -> list[float]:
        try:
            return self.embedder.embed_query(text)
        except Exception:
            return []

    def remember_turn(
        self,
        user_id: str,
        thread_id: str,
        question: str,
        answer: str,
        origin: str = "",
    ) -> list[dict[str, Any]]:
        try:
            items = parse_memory_items(self._extract(question, answer, origin))
        except Exception:
            items = []

        if not items:
            items = [{
                "kind": "episodic",
                "content": f"User asked: {question.strip()[:200]}",
                "importance": 0.3,
            }]

        stored: list[dict[str, Any]] = []
        for item in items[:4]:
            embedding = self._embed(item["content"])
            if self.store.add_memory(
                user_id,
                item["kind"],
                item["content"],
                embedding,
                item["importance"],
                source_thread=thread_id,
            ):
                stored.append(item)
        return stored

    def retrieve(
        self,
        user_id: str,
        thread_id: str,
        query: str,
        limit: int | None = None,
    ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        decision = route_memory(query)
        self.store.add_routing(
            user_id, thread_id, query, decision["kinds"], decision["rationale"]
        )

        hits = self.search(user_id, query, decision["kinds"], limit)
        if not hits:
            fallback = self.search(user_id, query, None, limit)
            if fallback:
                decision["rationale"] += "; routed kinds were empty, fell back to all memories"
                hits = fallback
        return decision, hits

    def search(
        self,
        user_id: str,
        query: str,
        kinds: list[str] | tuple[str, ...] | None = None,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        candidates = self.store.memories(user_id, kinds)
        if not candidates:
            return []

        query_vector = self._embed(query)
        scored = []
        for memory in candidates:
            similarity = (
                _cosine(query_vector, memory["embedding"])
                if memory["embedding"]
                else _overlap(query, memory["content"])
            )
            score = 0.75 * similarity + 0.25 * float(memory["importance"])
            scored.append((score, memory))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        top = scored[: limit or settings.memory_top_k]
        self.store.touch_memories([memory["id"] for _, memory in top])
        return [{**memory, "score": round(score, 3)} for score, memory in top]
