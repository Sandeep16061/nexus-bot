from typing import Any

from backend.agent.grader import SufficiencyDecision, grade_by_rerank_score
from backend.agent.plain_rag import _build_references, _format_context, _select_context_results
from backend.agent.reranker import get_reranker
from backend.agent.state import AgentState
from backend.config import settings
from backend.llm.providers import (
    generate_from_context,
    generate_from_mixed_context,
    judge_context_sufficiency,
)
from backend.search.web_search import search_web
from backend.store.vector_store import get_vector_store


def _with_memory(context: str, state: AgentState) -> str:
    """Prepend the conversation-memory block so generation keeps user continuity."""
    memory = (state.get("memory_context") or "").strip()
    if not memory:
        return context
    return f"{memory}\n\n---\n\n{context}"


def retrieve_node(state: AgentState) -> AgentState:
    top_k = state.get("top_k", settings.top_k)
    store = state.get("vector_store") or get_vector_store()
    retrieved = store.query(state["question"], top_k=top_k)
    return {"retrieved_results": retrieved}


def rerank_node(state: AgentState) -> AgentState:
    reranked = get_reranker().rerank(state["question"], state.get("retrieved_results", []))
    return {"reranked_results": reranked}


def grade_node(state: AgentState) -> AgentState:
    reranked = state.get("reranked_results", [])
    sufficiency = grade_by_rerank_score(reranked)
    selected_kb_results = []
    if sufficiency.grade == "sufficient":
        selected_kb_results = _select_context_results(reranked)
    elif sufficiency.grade == "borderline":
        selected_kb_results = reranked[: state.get("top_k", settings.top_k)]
    elif _has_local_keyword_signal(state["question"], reranked):
        sufficiency = SufficiencyDecision(
            grade="borderline",
            top_score=sufficiency.top_score,
            reason=(
                "Rerank score was low, but retrieved KB chunks contain query terms; "
                "sending to LLM judge before web fallback."
            ),
        )
        selected_kb_results = reranked[: state.get("top_k", settings.top_k)]

    return {
        "sufficiency": sufficiency,
        "selected_kb_results": selected_kb_results,
    }


def route_after_grade(state: AgentState) -> str:
    decision = state["sufficiency"]
    if decision.grade == "sufficient":
        return "generate_kb"
    if decision.grade == "borderline":
        return "judge"
    return "web_search"


def _has_local_keyword_signal(question: str, results: list[dict[str, Any]]) -> bool:
    tokens = _content_tokens(question)
    if not tokens:
        return False

    for result in results[:5]:
        metadata = result.get("metadata", {})
        haystack = " ".join([
            result.get("text", ""),
            str(metadata.get("source_file", "")),
            str(metadata.get("modality", "")),
        ]).lower()
        if any(token in haystack for token in tokens):
            return True
    return False


def _content_tokens(text: str) -> set[str]:
    stopwords = {
        "a",
        "an",
        "and",
        "are",
        "do",
        "done",
        "for",
        "have",
        "in",
        "is",
        "it",
        "of",
        "on",
        "should",
        "the",
        "think",
        "to",
        "we",
        "what",
        "with",
        "you",
    }
    return {
        token
        for token in "".join(char.lower() if char.isalnum() else " " for char in text).split()
        if len(token) >= 3 and token not in stopwords
    }


_SOURCE_NOUNS = ("knowledge base", "document", "pdf", "paper", "file")


def _web_search_query(question: str) -> str:
    query = question
    for marker in ("according to the", "according to"):
        index = query.lower().find(marker)
        if index == -1:
            continue
        comma = query.find(",", index)
        if comma != -1:
            query = query[comma + 1 :].strip()
        else:
            rest = query[index + len(marker) :]
            rest_lower = rest.lower()
            cut = 0
            for noun in _SOURCE_NOUNS:
                pos = rest_lower.find(noun)
                if pos != -1:
                    cut = max(cut, pos + len(noun))
            query = (rest[cut:] if cut else rest).strip()
        break

    influence_marker = "and how did that influence"
    index = query.lower().find(influence_marker)
    if index != -1:
        query = query[:index].strip(" ,.?")

    return query or question


def judge_node(state: AgentState) -> AgentState:
    context = _format_context(state.get("selected_kb_results", []))
    verdict = judge_context_sufficiency(state["question"], context)
    current = state["sufficiency"]

    if verdict == "SUFFICIENT":
        return {
            "sufficiency": SufficiencyDecision(
                grade="sufficient",
                top_score=current.top_score,
                reason="Borderline retrieval was judged sufficient by the LLM judge.",
            ),
            "selected_kb_results": _select_context_results(
                state.get("selected_kb_results", [])
            ),
        }

    return {
        "sufficiency": SufficiencyDecision(
            grade="insufficient",
            top_score=current.top_score,
            reason="Borderline retrieval was judged insufficient by the LLM judge.",
        )
    }


def route_after_judge(state: AgentState) -> str:
    if state["sufficiency"].grade == "sufficient":
        return "generate_kb"
    return "web_search"


def web_search_node(state: AgentState) -> AgentState:
    try:
        return {"web_results": search_web(_web_search_query(state["question"]))}
    except Exception as exc:
        return {
            "web_results": [],
            "web_error": str(exc),
        }


def generate_kb_node(state: AgentState) -> AgentState:
    kb_results = state.get("selected_kb_results", [])
    context = _with_memory(_format_context(kb_results), state)
    answer = generate_from_context(state["question"], context)
    return {
        "answer": answer,
        "source_origin": "Knowledge Base",
        "references": _build_references(kb_results),
    }


def generate_web_node(state: AgentState) -> AgentState:
    kb_results = _select_mixed_kb_results(state)
    web_results = _select_web_results(state.get("web_results", []))
    if not web_results:
        answer = (
            "The local knowledge base was not sufficient to answer this question, "
            "and web search could not be used. "
            f"Reason: {state.get('web_error', 'no web results returned')}"
        )
        return {
            "answer": answer,
            "source_origin": "Internet",
            "references": [],
        }

    context = _with_memory(_format_combined_context(kb_results, web_results), state)
    answer = generate_from_mixed_context(state["question"], context)
    references = _build_combined_references(kb_results, web_results)
    source_origin = "Both" if kb_results else "Internet"

    return {
        "answer": answer,
        "source_origin": source_origin,
        "references": references,
    }


_DOCUMENT_MARKERS = ("according to", "pdf", "document", "paper", "knowledge base", "summar")


def _select_mixed_kb_results(state: AgentState) -> list[dict[str, Any]]:
    """Knowledge-base chunks to carry into the web-fallback answer.

    Grading usually pre-selects chunks. When it did not, a question that explicitly
    points at the document still uses the best retrieved chunks, so the answer can
    combine the PDF with the web instead of silently dropping the local context.
    """
    question = state["question"].lower()
    mentions_document = any(marker in question for marker in _DOCUMENT_MARKERS)

    kb_results = state.get("selected_kb_results") or []
    if not kb_results and mentions_document:
        kb_results = state.get("reranked_results", [])[:2]
    if not kb_results:
        return []

    return kb_results[:3] if mentions_document else kb_results[:1]


def _select_web_results(web_results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    useful = [
        result
        for result in web_results
        if result.get("content") and result.get("url")
    ]
    return useful[:3]


def _format_combined_context(
    kb_results: list[dict[str, Any]],
    web_results: list[dict[str, Any]],
) -> str:
    blocks = []
    ref_id = 1

    for result in kb_results:
        metadata = result["metadata"]
        page = metadata.get("page", "")
        location = f" page {page}" if page != "" else ""
        blocks.append(
            f"[{ref_id}] Knowledge Base: {metadata['source_file']}{location}\n"
            f"{result['text']}"
        )
        ref_id += 1

    for result in web_results:
        blocks.append(
            f"[{ref_id}] Internet: {result['title']}\n"
            f"URL: {result['url']}\n"
            f"{result['content']}"
        )
        ref_id += 1

    return "\n\n".join(blocks)


def _build_combined_references(
    kb_results: list[dict[str, Any]],
    web_results: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    references = _build_references(kb_results)
    next_ref_id = len(references) + 1

    for result in web_results:
        references.append({
            "ref_id": next_ref_id,
            "source_file": result["url"],
            "modality": "web",
            "title": result["title"],
            "page": "",
            "timestamp": "",
            "distance": None,
            "rerank_score": None,
            "web_score": result.get("score"),
        })
        next_ref_id += 1

    return references
