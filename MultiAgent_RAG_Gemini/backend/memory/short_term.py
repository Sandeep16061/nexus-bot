"""Short-term memory: one summary buffer per conversation thread.

The last few messages stay verbatim; older turns are compressed into a running
summary so a long thread still fits in the prompt.
"""

from typing import Any, Callable

from backend.config import settings
from backend.llm.providers import summarize_conversation
from backend.memory.store import MemoryStore


Summarizer = Callable[[str, str], str]


def _default_summarizer(previous_summary: str, transcript: str) -> str:
    return summarize_conversation(previous_summary, transcript)


class SummaryBufferMemory:
    """Keep the last `max_messages` messages verbatim; fold the rest into a summary."""

    def __init__(
        self,
        store: MemoryStore,
        max_messages: int | None = None,
        summarizer: Summarizer | None = None,
    ):
        self.store = store
        self.max_messages = max_messages or settings.short_term_window
        self._summarize = summarizer or _default_summarizer

    def context(self, user_id: str, thread_id: str) -> dict[str, Any]:
        state = self.store.get_summary(user_id, thread_id)
        buffered = self.store.messages(
            user_id, thread_id, after_id=state["covered_until"]
        )
        return {
            "summary": state["summary"],
            "covered_until": state["covered_until"],
            "messages": buffered,
        }

    def update(self, user_id: str, thread_id: str) -> dict[str, Any]:
        """Fold the oldest buffered messages into the summary once the buffer overflows."""
        state = self.store.get_summary(user_id, thread_id)
        pending = self.store.messages(user_id, thread_id, after_id=state["covered_until"])
        if len(pending) <= self.max_messages:
            return {"summarized": False, "summary": state["summary"]}

        overflow = len(pending) - self.max_messages
        overflow += overflow % 2  # never split a user/assistant pair
        folded = pending[:overflow]
        transcript = "\n".join(f"{item['role']}: {item['content']}" for item in folded)

        try:
            summary = self._summarize(state["summary"], transcript).strip()
        except Exception:
            summary = self._fallback(state["summary"], transcript)

        self.store.set_summary(user_id, thread_id, summary, folded[-1]["id"])
        return {"summarized": True, "summary": summary, "folded": len(folded)}

    @staticmethod
    def _fallback(previous_summary: str, transcript: str) -> str:
        merged = f"{previous_summary}\n{transcript}".strip()
        return merged[-2000:]
