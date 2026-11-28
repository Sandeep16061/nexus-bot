from backend.agent.ask import _print_result
from backend.agent.graph import run_agent
from backend.config import settings
from backend.processing.device import resolve_device


def main() -> None:
    print(f"Agentic RAG chat ready. Local model device: {resolve_device()}")
    print("Type a question, or type 'exit' to quit.\n")

    while True:
        try:
            question = input("question> ").strip()
        except EOFError:
            break
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        result = run_agent(question, top_k=settings.top_k)
        _print_result(
            answer=result["answer"],
            source_origin=result["source_origin"],
            references=result["references"],
            sufficiency=result.get("sufficiency"),
        )
        print()


if __name__ == "__main__":
    main()
