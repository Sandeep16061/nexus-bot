from functools import lru_cache

from langgraph.graph import END, StateGraph

from backend.agent.nodes import (
    generate_kb_node,
    generate_web_node,
    grade_node,
    judge_node,
    rerank_node,
    retrieve_node,
    route_after_grade,
    route_after_judge,
    web_search_node,
)
from backend.agent.state import AgentState
from backend.config import settings
from backend.store.vector_store import VectorStore


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("retrieve", retrieve_node)
    graph.add_node("rerank", rerank_node)
    graph.add_node("grade", grade_node)
    graph.add_node("judge", judge_node)
    graph.add_node("web_search", web_search_node)
    graph.add_node("generate_kb", generate_kb_node)
    graph.add_node("generate_web", generate_web_node)

    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "rerank")
    graph.add_edge("rerank", "grade")
    graph.add_conditional_edges(
        "grade",
        route_after_grade,
        {
            "generate_kb": "generate_kb",
            "judge": "judge",
            "web_search": "web_search",
        },
    )
    graph.add_conditional_edges(
        "judge",
        route_after_judge,
        {
            "generate_kb": "generate_kb",
            "web_search": "web_search",
        },
    )
    graph.add_edge("web_search", "generate_web")
    graph.add_edge("generate_kb", END)
    graph.add_edge("generate_web", END)

    return graph.compile()


@lru_cache(maxsize=1)
def get_graph():
    return build_graph()


def run_agent(
    question: str,
    top_k: int = settings.top_k,
    store: VectorStore | None = None,
    memory_context: str = "",
) -> AgentState:
    state = {"question": question, "top_k": top_k, "memory_context": memory_context}
    if store is not None:
        state["vector_store"] = store
    return get_graph().invoke(state)


if __name__ == "__main__":
    result = run_agent("What accuracy did the model achieve?", top_k=5)
    print(result["answer"])
    print(f"\nSource origin: {result['source_origin']}")
    print(f"Sufficiency: {result['sufficiency'].grade}")
