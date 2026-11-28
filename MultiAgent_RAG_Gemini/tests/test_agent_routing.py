from backend.agent.grader import SufficiencyDecision
from backend.agent.graph import run_agent
from backend.agent.nodes import _web_search_query
from backend.agent.plain_rag import _select_context_results


def _kb_result(text: str, score: float = 0.8) -> dict:
    return {
        "text": text,
        "metadata": {
            "source_file": "Nunnari_Labs.pdf",
            "modality": "pdf",
            "page": 2,
            "timestamp": "",
            "chunk_id": "chunk-1",
            "ingested_at": "2026-06-09T00:00:00+00:00",
        },
        "distance": 0.2,
        "rerank_score": score,
        "rerank_raw_score": 1.0,
    }


def test_select_context_results_prefers_top_source():
    top = _kb_result("offer letter", 0.9)
    top["metadata"] = dict(top["metadata"], source_file="Derrick Intern Offer Letter.pdf")
    same_source = _kb_result("confidentiality", 0.02)
    same_source["metadata"] = dict(same_source["metadata"], source_file="Derrick Intern Offer Letter.pdf")
    other_source = _kb_result("cnn report", 0.03)
    other_source["metadata"] = dict(other_source["metadata"], source_file="Nunnari_Labs.pdf")

    selected = _select_context_results([top, other_source, same_source])

    assert selected == [top, same_source]


def test_sufficient_kb_branch(monkeypatch):
    monkeypatch.setattr(
        "backend.agent.nodes.get_vector_store",
        lambda: type("Store", (), {"query": lambda self, question, top_k: [_kb_result("accuracy 94.12%", 0.8)]})(),
    )
    monkeypatch.setattr(
        "backend.agent.nodes.get_reranker",
        lambda: type("Reranker", (), {"rerank": lambda self, question, results: results})(),
    )
    monkeypatch.setattr("backend.agent.nodes.generate_from_context", lambda question, context: "KB answer")

    result = run_agent("What accuracy did the model achieve?", top_k=5)

    assert result["source_origin"] == "Knowledge Base"
    assert result["answer"] == "KB answer"
    assert result["sufficiency"].grade == "sufficient"
    assert result["references"][0]["modality"] == "pdf"


def test_insufficient_branch_uses_internet_only(monkeypatch):
    weak = _kb_result("unrelated cnn text", 0.0)
    monkeypatch.setattr(
        "backend.agent.nodes.get_vector_store",
        lambda: type("Store", (), {"query": lambda self, question, top_k: [weak]})(),
    )
    monkeypatch.setattr(
        "backend.agent.nodes.get_reranker",
        lambda: type("Reranker", (), {"rerank": lambda self, question, results: results})(),
    )
    monkeypatch.setattr(
        "backend.agent.nodes.search_web",
        lambda question: [{"title": "World Cup", "url": "https://example.com", "content": "Argentina won.", "score": 0.9}],
    )
    monkeypatch.setattr("backend.agent.nodes.generate_from_mixed_context", lambda question, context: "Web answer")

    result = run_agent("Who won the 2022 FIFA World Cup?", top_k=5)

    assert result["source_origin"] == "Internet"
    assert result["answer"] == "Web answer"
    assert result["sufficiency"].grade == "insufficient"
    assert [ref["modality"] for ref in result["references"]] == ["web"]


def test_low_score_local_keyword_goes_to_judge_then_kb(monkeypatch):
    weak_but_local = _kb_result("CNN Convolutional Neural Network architecture with Conv2d pad=1", 0.0)
    monkeypatch.setattr(
        "backend.agent.nodes.get_vector_store",
        lambda: type("Store", (), {"query": lambda self, question, top_k: [weak_but_local]})(),
    )
    monkeypatch.setattr(
        "backend.agent.nodes.get_reranker",
        lambda: type("Reranker", (), {"rerank": lambda self, question, results: results})(),
    )
    monkeypatch.setattr("backend.agent.nodes.judge_context_sufficiency", lambda question, context: "SUFFICIENT")
    monkeypatch.setattr("backend.agent.nodes.generate_from_context", lambda question, context: "Judge-approved KB answer")

    result = run_agent("How can we improve the CNN?", top_k=5)

    assert result["source_origin"] == "Knowledge Base"
    assert result["answer"] == "Judge-approved KB answer"
    assert result["sufficiency"].grade == "sufficient"
    assert "LLM judge" in result["sufficiency"].reason


def test_mixed_branch_keeps_kb_and_web_separate(monkeypatch):
    kb = _kb_result("Nunnari PDF discusses CNN architecture, not football.", 0.02)
    monkeypatch.setattr(
        "backend.agent.nodes.get_vector_store",
        lambda: type("Store", (), {"query": lambda self, question, top_k: [kb]})(),
    )
    monkeypatch.setattr(
        "backend.agent.nodes.get_reranker",
        lambda: type("Reranker", (), {"rerank": lambda self, question, results: results})(),
    )
    monkeypatch.setattr("backend.agent.nodes.judge_context_sufficiency", lambda question, context: "INSUFFICIENT")
    monkeypatch.setattr(
        "backend.agent.nodes.search_web",
        lambda question: [{"title": "World Cup", "url": "https://example.com", "content": "Argentina won.", "score": 0.9}],
    )
    monkeypatch.setattr(
        "backend.agent.nodes.generate_from_mixed_context",
        lambda question, context: "Argentina won; no KB-supported CNN influence.",
    )

    result = run_agent(
        "According to the Nunnari Labs PDF, who won the 2022 FIFA World Cup, and how did that influence the CNN?",
        top_k=5,
    )

    assert result["source_origin"] == "Both"
    assert result["answer"] == "Argentina won; no KB-supported CNN influence."
    assert [ref["modality"] for ref in result["references"]] == ["pdf", "web"]


def test_missing_web_search_key_does_not_crash(monkeypatch):
    weak = _kb_result("unrelated local text", 0.0)
    monkeypatch.setattr(
        "backend.agent.nodes.get_vector_store",
        lambda: type("Store", (), {"query": lambda self, question, top_k: [weak]})(),
    )
    monkeypatch.setattr(
        "backend.agent.nodes.get_reranker",
        lambda: type("Reranker", (), {"rerank": lambda self, question, results: results})(),
    )
    monkeypatch.setattr("backend.agent.nodes.search_web", lambda question: (_ for _ in ()).throw(RuntimeError("missing key")))

    result = run_agent("Who won the World Cup?", top_k=5)

    assert "web search could not be used" in result["answer"]
    assert result["web_error"] == "missing key"


def test_web_search_query_removes_kb_noise():
    query = _web_search_query(
        "According to the Nunnari Labs PDF, who won the 2022 FIFA World Cup, "
        "and how did that influence the CNN model architecture?"
    )

    assert query == "who won the 2022 FIFA World Cup"
