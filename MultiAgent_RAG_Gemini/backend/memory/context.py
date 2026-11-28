"""Render short-term and long-term memory into one prompt block."""

from typing import Any


def build_memory_context(
    summary: str,
    messages: list[dict[str, Any]],
    hits: list[dict[str, Any]],
) -> str:
    sections: list[str] = []

    if summary.strip():
        sections.append(f"Summary of earlier turns:\n{summary.strip()}")

    if messages:
        lines = [
            f"{item['role']}: {item['content'][:600]}"
            for item in messages[-6:]
        ]
        sections.append("Recent turns:\n" + "\n".join(lines))

    if hits:
        lines = [f"- ({hit['kind']}) {hit['content']}" for hit in hits]
        sections.append("Relevant long-term memories:\n" + "\n".join(lines))

    if not sections:
        return ""

    body = "\n\n".join(sections)
    return (
        "Conversation memory (use it for continuity and user preferences; "
        "never cite it as a source):\n\n" + body
    )
