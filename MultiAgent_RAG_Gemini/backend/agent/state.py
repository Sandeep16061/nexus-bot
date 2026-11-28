from typing import Any, Literal, TypedDict

from backend.agent.grader import SufficiencyDecision


SourceOrigin = Literal["Knowledge Base", "Internet", "Both"]


class AgentState(TypedDict, total=False):
    question: str
    top_k: int
    memory_context: str
    vector_store: Any
    retrieved_results: list[dict[str, Any]]
    reranked_results: list[dict[str, Any]]
    selected_kb_results: list[dict[str, Any]]
    sufficiency: SufficiencyDecision
    web_results: list[dict[str, Any]]
    web_error: str
    answer: str
    source_origin: SourceOrigin
    references: list[dict[str, Any]]
