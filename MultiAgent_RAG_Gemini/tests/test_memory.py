import json

import pytest

from backend.agent.nodes import _with_memory
from backend.memory.long_term import LongTermMemory, parse_memory_items, route_memory
from backend.memory.manager import ConversationMemory
from backend.memory.short_term import SummaryBufferMemory
from backend.memory.store import MemoryStore


class FakeEmbedder:
    """Two-dimensional stand-in so the tests never load sentence-transformers."""

    def embed_query(self, text: str) -> list[float]:
        return [1.0, 0.0] if "budget" in text.lower() else [0.0, 1.0]

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(text) for text in texts]


@pytest.fixture
def store(tmp_path) -> MemoryStore:
    return MemoryStore(tmp_path / "memory.db")


def test_messages_round_trip_with_references(store):
    store.add_message("alice", "t1", "user", "hello")
    store.add_message(
        "alice", "t1", "assistant", "hi", origin="Knowledge Base", references=[{"ref_id": 1}]
    )
    messages = store.messages("alice", "t1")
    assert [message["role"] for message in messages] == ["user", "assistant"]
    assert messages[1]["references"][0]["ref_id"] == 1
    assert store.threads("alice")[0]["messages"] == 2


def test_same_thread_id_is_private_to_each_user(store):
    store.add_message("alice", "chat-1", "user", "alpha")
    store.add_message("bob", "chat-1", "user", "beta")
    assert [m["content"] for m in store.messages("alice", "chat-1")] == ["alpha"]
    assert [m["content"] for m in store.messages("bob", "chat-1")] == ["beta"]

    store.delete_thread("alice", "chat-1")
    assert store.messages("alice", "chat-1") == []
    assert [t["thread_id"] for t in store.threads("bob")] == ["chat-1"]
    assert [user["user_id"] for user in store.users()] == ["alice", "bob"]


def test_long_term_memory_is_shared_across_a_users_threads(store):
    store.add_memory("alice", "semantic", "The budget is 4.7M USD", [1.0, 0.0], 0.9, "chat-1")
    memory = LongTermMemory(store, embedder=FakeEmbedder(), extractor=lambda *a: "[]")

    _, hits = memory.retrieve("alice", "chat-2", "what is the budget?")
    assert hits[0]["content"].startswith("The budget")
    assert hits[0]["source_thread"] == "chat-1"

    _, other = memory.retrieve("bob", "chat-2", "what is the budget?")
    assert other == []


def test_summary_buffer_waits_until_overflow(store):
    buffer = SummaryBufferMemory(store, max_messages=4, summarizer=lambda p, t: "x")
    store.add_message("alice", "t", "user", "q")
    assert buffer.update("alice", "t")["summarized"] is False


def test_summary_buffer_folds_oldest_turns(store):
    calls = []

    def summarizer(previous: str, transcript: str) -> str:
        calls.append((previous, transcript))
        return "running summary"

    buffer = SummaryBufferMemory(store, max_messages=4, summarizer=summarizer)
    for index in range(3):
        store.add_message("alice", "t", "user", f"q{index}")
        store.add_message("alice", "t", "assistant", f"a{index}")

    assert buffer.update("alice", "t")["summarized"] is True
    context = buffer.context("alice", "t")
    assert context["summary"] == "running summary"
    assert len(context["messages"]) == 4
    assert "q0" in calls[0][1]
    assert "q2" not in calls[0][1]


def test_short_term_memory_is_isolated_per_thread(store):
    buffer = SummaryBufferMemory(store, max_messages=2, summarizer=lambda p, t: "sum" )
    for index in range(2):
        store.add_message("alice", "chat-1", "user", f"q{index}")
        store.add_message("alice", "chat-1", "assistant", f"a{index}")
    store.add_message("alice", "chat-2", "user", "another thread")

    assert buffer.update("alice", "chat-1")["summarized"] is True
    assert buffer.update("alice", "chat-2")["summarized"] is False
    assert buffer.context("alice", "chat-2")["summary"] == ""
    assert len(buffer.context("alice", "chat-1")["messages"]) == 2


def test_summary_buffer_survives_summarizer_failure(store):
    def boom(previous: str, transcript: str) -> str:
        raise RuntimeError("groq down")

    buffer = SummaryBufferMemory(store, max_messages=2, summarizer=boom)
    for index in range(2):
        store.add_message("alice", "t", "user", f"q{index}")
        store.add_message("alice", "t", "assistant", f"a{index}")

    result = buffer.update("alice", "t")
    assert result["summarized"] is True
    assert "q0" in result["summary"]


def test_router_defaults_to_semantic_and_episodic():
    decision = route_memory("what is the total?")
    assert decision["kinds"] == ["episodic", "semantic"]
    assert decision["rationale"]


def test_router_selects_procedural_and_reflection():
    assert "procedural" in route_memory("how do i ingest a pdf?")["kinds"]
    assert "reflection" in route_memory("why did you get that wrong last time?")["kinds"]


def test_parse_memory_items_tolerates_code_fences():
    raw = (
        "```json\n[{\"kind\": \"semantic\", \"content\": \"User prefers tables\", "
        "\"importance\": 0.9}, {\"kind\": \"bogus\", \"content\": \"x\"}, "
        "{\"kind\": \"episodic\", \"content\": \"\"}]\n```"
    )
    assert parse_memory_items(raw) == [
        {"kind": "semantic", "content": "User prefers tables", "importance": 0.9}
    ]
    assert parse_memory_items("no json here") == []


def test_remember_turn_splits_kinds_and_dedupes(store):
    def extractor(question: str, answer: str, origin: str) -> str:
        return json.dumps([
            {"kind": "semantic", "content": "Budget is 4.7M USD", "importance": 0.9},
            {"kind": "reflection", "content": "Answer missed page 3", "importance": 0.6},
        ])

    memory = LongTermMemory(store, embedder=FakeEmbedder(), extractor=extractor)
    assert len(memory.remember_turn("alice", "chat-1", "q", "a", "Both")) == 2
    assert memory.remember_turn("alice", "chat-2", "q", "a", "Both") == []
    assert {item["kind"] for item in store.memories("alice")} == {"semantic", "reflection"}
    assert {item["source_thread"] for item in store.memories("alice")} == {"chat-1"}


def test_remember_turn_falls_back_to_episodic(store):
    def boom(question: str, answer: str, origin: str) -> str:
        raise RuntimeError("llm down")

    memory = LongTermMemory(store, embedder=FakeEmbedder(), extractor=boom)
    stored = memory.remember_turn("alice", "chat-1", "What is the budget?", "4.7M", "")
    assert stored[0]["kind"] == "episodic"
    assert "What is the budget?" in stored[0]["content"]


def test_retrieve_routes_records_and_ranks(store):
    store.add_memory("alice", "semantic", "The budget is 4.7M USD", [1.0, 0.0], 0.9)
    store.add_memory("alice", "procedural", "Always ingest PDFs first", [0.0, 1.0], 0.5)
    memory = LongTermMemory(store, embedder=FakeEmbedder(), extractor=lambda *a: "[]")

    decision, hits = memory.retrieve("alice", "chat-1", "what is the budget?")
    assert "semantic" in decision["kinds"]
    assert hits[0]["content"].startswith("The budget")
    assert store.routing_history("alice", "chat-1")[0]["kinds"] == decision["kinds"]
    assert store.memories("alice")[0]["uses"] == 1


def test_retrieve_falls_back_when_routed_kinds_are_empty(store):
    store.add_memory("alice", "procedural", "Ingest PDFs first", [0.0, 1.0], 0.5)
    memory = LongTermMemory(store, embedder=FakeEmbedder(), extractor=lambda *a: "[]")

    decision, hits = memory.retrieve("alice", "chat-1", "hello there")
    assert [hit["kind"] for hit in hits] == ["procedural"]
    assert "fell back" in decision["rationale"]


def test_manager_creates_threads_and_titles_them(store):
    memory = ConversationMemory("alice", store=store)
    first = memory.create_thread()
    assert first == "chat-1"
    memory.record_user(first, "What is the Transformer architecture?")
    assert memory.title(first).startswith("What is the Transformer")

    second = memory.create_thread()
    assert second == "chat-2"
    assert [thread["thread_id"] for thread in memory.threads()] == ["chat-1", "chat-2"]

    memory.delete_thread(second)
    assert memory.thread_ids() == [first]


def test_manager_records_assistant_with_references(store):
    memory = ConversationMemory("alice", store=store)
    memory.record_assistant("chat-1", "answer [1]", "Knowledge Base", [{"ref_id": 1, "page": 3}])
    stored = store.messages("alice", "chat-1")
    assert stored[0]["references"] == [{"ref_id": 1, "page": 3}]


def test_manager_builds_context_from_shared_long_term_memory(store):
    memory = ConversationMemory(
        "alice",
        store=store,
        short_term=SummaryBufferMemory(store, max_messages=4, summarizer=lambda p, t: "sum"),
        long_term=LongTermMemory(
            store,
            embedder=FakeEmbedder(),
            extractor=lambda *a: json.dumps(
                [{"kind": "semantic", "content": "The budget is 4.7M USD", "importance": 0.9}]
            ),
        ),
    )
    memory.record_user("chat-1", "What is the budget?")
    memory.record_assistant("chat-1", "4.7M", "Knowledge Base")
    memory.after_turn("chat-1", "What is the budget?", "4.7M", "Knowledge Base")

    created = memory.create_thread()
    context = memory.context_for(created, "and the total?")
    assert "Conversation memory" in context["text"]
    assert "The budget is 4.7M USD" in context["text"]
    assert context["routing"]["kinds"]
    assert store.routing_history("alice", created)[0]["thread_id"] == created


def test_memory_block_is_prepended_to_retrieved_context():
    block = _with_memory("DOC CONTEXT", {"memory_context": "Conversation memory: prefs"})
    assert block.startswith("Conversation memory: prefs")
    assert block.endswith("DOC CONTEXT")
    assert _with_memory("DOC CONTEXT", {}) == "DOC CONTEXT"
