import argparse

from backend.agent.graph import run_agent
from backend.config import settings
from backend.agent.plain_rag import answer_question


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask a question with the agentic RAG workflow.")
    parser.add_argument("question", help="Question to answer using retrieved context.")
    parser.add_argument("--top-k", type=int, default=settings.top_k, help="Number of chunks to retrieve.")
    parser.add_argument("--plain", action="store_true", help="Use plain KB-only RAG without LangGraph/web fallback.")
    parser.add_argument("--no-rerank", action="store_true", help="Skip cross-encoder reranking.")
    args = parser.parse_args()

    if args.plain:
        result = answer_question(args.question, top_k=args.top_k, use_reranker=not args.no_rerank)
        _print_result(
            answer=result.answer,
            source_origin=result.source_origin,
            references=result.references,
            sufficiency=result.sufficiency,
        )
        return

    result = run_agent(args.question, top_k=args.top_k)
    _print_result(
        answer=result["answer"],
        source_origin=result["source_origin"],
        references=result["references"],
        sufficiency=result.get("sufficiency"),
    )


def _print_result(answer: str, source_origin: str, references: list[dict], sufficiency=None) -> None:
    print(answer)
    print(f"\nSource origin: {source_origin}")
    if sufficiency:
        print(f"Sufficiency: {_format_sufficiency(sufficiency)}")
    print("\nReferences:")
    for reference in references:
        location = _format_reference_location(reference)
        score = _format_rerank_score(reference)
        print(
            f"[{reference['ref_id']}] {reference['source_file']} "
            f"({reference['modality']}){location}{score}"
        )


def _format_reference_location(reference: dict) -> str:
    if reference.get("page") != "":
        return f", page {reference['page']}"
    if reference.get("timestamp"):
        return f", {reference['timestamp']}"
    return ""


def _format_sufficiency(sufficiency) -> str:
    if sufficiency.top_score < 0.001:
        return f"{sufficiency.grade} (LLM judge)"
    return f"{sufficiency.grade} (top score: {sufficiency.top_score:.3f})"


def _format_rerank_score(reference: dict) -> str:
    score = reference.get("rerank_score")
    if score is None or score < 0.001:
        return ""
    return f", rerank={score:.3f}"


if __name__ == "__main__":
    main()
