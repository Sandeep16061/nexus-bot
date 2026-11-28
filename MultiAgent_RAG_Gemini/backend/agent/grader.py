from dataclasses import dataclass
from typing import Any, Literal

from backend.config import settings


Grade = Literal["sufficient", "insufficient", "borderline"]


@dataclass(frozen=True)
class SufficiencyDecision:
    grade: Grade
    top_score: float
    reason: str


def grade_by_rerank_score(
    reranked_results: list[dict[str, Any]],
    high: float = settings.rerank_high,
    low: float = settings.rerank_low,
) -> SufficiencyDecision:
    if not reranked_results:
        return SufficiencyDecision(
            grade="insufficient",
            top_score=0.0,
            reason="No local knowledge base results were retrieved.",
        )

    top_score = float(reranked_results[0].get("rerank_score", 0.0))

    if top_score >= high:
        return SufficiencyDecision(
            grade="sufficient",
            top_score=top_score,
            reason=f"Top rerank score {top_score:.3f} is above high threshold {high:.3f}.",
        )

    if top_score < low:
        return SufficiencyDecision(
            grade="insufficient",
            top_score=top_score,
            reason=f"Top rerank score {top_score:.3f} is below low threshold {low:.3f}.",
        )

    return SufficiencyDecision(
        grade="borderline",
        top_score=top_score,
        reason=(
            f"Top rerank score {top_score:.3f} is between "
            f"{low:.3f} and {high:.3f}; later the LLM judge handles this band."
        ),
    )
