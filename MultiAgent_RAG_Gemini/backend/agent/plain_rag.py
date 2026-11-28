from dataclasses import dataclass
from typing import Any

from backend.agent.grader import SufficiencyDecision, grade_by_rerank_score
from backend.agent.reranker import get_reranker
from backend.config import settings
from backend.llm.providers import generate_from_context
from backend.store.vector_store import VectorStore


@dataclass
class RagResult:
    question: str
    answer: str
    source_origin: str
    references: list[dict[str, Any]]
    sufficiency: SufficiencyDecision | None = None


def answer_question(
    question: str,
    top_k: int = settings.top_k,
    use_reranker: bool = True,
    store: VectorStore | None = None,
) -> RagResult:
    store = store or VectorStore()
    retrieved = store.query(question, top_k=top_k)
    results = get_reranker().rerank(question, retrieved) if use_reranker else retrieved
    sufficiency = grade_by_rerank_score(results) if use_reranker else None
    selected_results = _select_context_results(results) if use_reranker else results
    context = _format_context(selected_results)
    answer = generate_from_context(question, context)

    return RagResult(
        question=question,
        answer=answer,
        source_origin="Knowledge Base",
        references=_build_references(selected_results),
        sufficiency=sufficiency,
    )


def _select_context_results(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not results:
        return []

    top_source = results[0]["metadata"].get("source_file")
    selected = [
        result
        for result in results
        if (
            result.get("rerank_score", 0.0) >= settings.rerank_low
            and result["metadata"].get("source_file") == top_source
        )
    ]
    return selected or [results[0]]


def _format_context(results: list[dict[str, Any]]) -> str:
    blocks = []
    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]
        location = _format_location(metadata)
        blocks.append(
            f"[{index}] Source: {metadata['source_file']} {location}\n"
            f"{result['text']}"
        )
    return "\n\n".join(blocks)


def _build_references(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    references = []
    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]
        references.append({
            "ref_id": index,
            "source_file": metadata["source_file"],
            "modality": metadata["modality"],
            "page": metadata.get("page", ""),
            "timestamp": metadata.get("timestamp", ""),
            "distance": result["distance"],
            "rerank_score": result.get("rerank_score"),
        })
    return references


def _format_location(metadata: dict[str, Any]) -> str:
    page = metadata.get("page", "")
    timestamp = metadata.get("timestamp", "")

    if page != "":
        return f"(page {page})"
    if timestamp:
        return f"({timestamp})"
    return ""


if __name__ == "__main__":
    result = answer_question("What is this document about?", top_k=3)
    print(result.answer)
    print("\nReferences:")
    for reference in result.references:
        print(reference)
