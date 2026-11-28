"""Facade over the shared long-term memory and per-thread short-term memory."""

from typing import Any

from backend.memory.context import build_memory_context
from backend.memory.long_term import LongTermMemory
from backend.memory.short_term import SummaryBufferMemory
from backend.memory.store import MemoryStore, get_memory_store

DEFAULT_TITLE = "New conversation"


class ConversationMemory:
    """Everything belonging to one user: many threads, one shared memory bank."""

    def __init__(
        self,
        user_id: str,
        store: MemoryStore | None = None,
        short_term: SummaryBufferMemory | None = None,
        long_term: LongTermMemory | None = None,
    ):
        self.user_id = (user_id or "").strip()
        self.store = store or get_memory_store()
        self.short_term = short_term or SummaryBufferMemory(self.store)
        self.long_term = long_term or LongTermMemory(self.store)

    # ---------------------------------------------------------------- threads
    def threads(self) -> list[dict[str, Any]]:
        return self.store.threads(self.user_id)

    def thread_ids(self) -> list[str]:
        return [thread["thread_id"] for thread in self.threads()]

    def create_thread(self, title: str = DEFAULT_TITLE) -> str:
        existing = set(self.thread_ids())
        index = 1
        while f"chat-{index}" in existing:
            index += 1
        thread_id = f"chat-{index}"
        self.store.ensure_thread(self.user_id, thread_id, title)
        return thread_id

    def delete_thread(self, thread_id: str) -> None:
        self.store.delete_thread(self.user_id, thread_id)

    def clear_thread(self, thread_id: str) -> None:
        """Drop the short-term memory of one thread, keeping shared long-term memory."""
        self.store.clear_messages(self.user_id, thread_id)

    def messages(self, thread_id: str, limit: int | None = None) -> list[dict[str, Any]]:
        return self.store.messages(self.user_id, thread_id, limit=limit)

    def title(self, thread_id: str) -> str:
        thread = self.store.thread(self.user_id, thread_id)
        if not thread:
            return DEFAULT_TITLE
        return thread["title"] or DEFAULT_TITLE

    # ----------------------------------------------------------------- memory
    def context_for(self, thread_id: str, query: str) -> dict[str, Any]:
        """Assemble this thread's buffer plus long-term memories shared by the user."""
        short = self.short_term.context(self.user_id, thread_id)
        decision, hits = self.long_term.retrieve(self.user_id, thread_id, query)
        return {
            "text": build_memory_context(short["summary"], short["messages"], hits),
            "short_term": short,
            "long_term": hits,
            "routing": decision,
        }

    def record_user(self, thread_id: str, content: str) -> int:
        first_message = self.store.message_count(self.user_id, thread_id) == 0
        message_id = self.store.add_message(self.user_id, thread_id, "user", content)
        if first_message and self.title(thread_id) == DEFAULT_TITLE:
            self.store.rename_thread(self.user_id, thread_id, content.strip()[:48] or DEFAULT_TITLE)
        return message_id

    def record_assistant(
        self,
        thread_id: str,
        content: str,
        origin: str = "",
        references: list[dict[str, Any]] | None = None,
    ) -> int:
        return self.store.add_message(
            self.user_id, thread_id, "assistant", content, origin, references
        )

    def after_turn(
        self,
        thread_id: str,
        question: str,
        answer: str,
        origin: str = "",
    ) -> dict[str, Any]:
        """Refresh this thread's buffer, then extract long-term memories for the user."""
        summary = self.short_term.update(self.user_id, thread_id)
        memories = self.long_term.remember_turn(
            self.user_id, thread_id, question, answer, origin
        )
        return {"summary": summary, "memories": memories}
