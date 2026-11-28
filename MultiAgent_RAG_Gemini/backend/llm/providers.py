import re
from functools import lru_cache

from openai import OpenAI

from backend.config import settings


SYSTEM_PROMPT = """You answer questions using the provided context.
If the context does not contain enough information, say what is missing.
If code or framework defaults are relevant, clearly label them as an inference from the framework default.
Do not invent facts. Keep the answer concise and cite sources using [1], [2], etc.
A "Conversation memory" block may precede the context: use it for continuity and user preferences, but never cite it."""


MIXED_CONTEXT_PROMPT = """You answer using two possible context types: Knowledge Base and Internet.
If the question has multiple parts, answer every part that is supported by either context type.
Clearly separate facts found in the Knowledge Base from facts found on the Internet.
If a claim asks whether an Internet fact influenced a Knowledge Base document, only say yes if the Knowledge Base context supports that relationship.
Do not invent relationships between sources. Cite sources using [1], [2], etc.
A "Conversation memory" block may precede the context: use it for continuity, but never cite it."""


MEMORY_SUMMARY_PROMPT = """You maintain the running summary of a conversation.
Rewrite the summary so it covers the previous summary plus the new turns.
Keep decisions, names, numbers, open questions and user preferences.
Write at most 150 words, plain text, no bullet list and no preamble."""


MEMORY_EXTRACT_PROMPT = """You extract durable memories from one question/answer turn.
Return ONLY a JSON array. Each item: {"kind": "...", "content": "...", "importance": 0.0-1.0}
Allowed kinds:
- "semantic": stable facts or preferences about the user, their project, or their data.
- "procedural": how a task is done here, a workflow, or a rule worth reusing.
- "episodic": what happened in this turn, in one sentence.
- "reflection": a short self-critique of the answer: what was missing, weak, or unsupported.
Rules: at most one item per kind; skip kinds with nothing durable to store;
content must stand alone without the question; never invent facts."""


JUDGE_PROMPT = (
    "You are a retrieval sufficiency judge. Decide whether the context contains "
    "enough information to answer the question. Return exactly one token: "
    "SUFFICIENT or INSUFFICIENT."
)


@lru_cache(maxsize=1)
def _client() -> OpenAI:
    """Groq exposes an OpenAI-compatible endpoint, so the OpenAI SDK is reused here."""
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to .env before running RAG generation.")

    return OpenAI(api_key=settings.groq_api_key, base_url=settings.llm_base_url)


def _complete(system_prompt: str, question: str, context: str, model: str, temperature: float) -> str:
    response = _client().chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Question:\n{question}\n\nContext:\n{context}"},
        ],
        temperature=temperature,
    )
    return _normalize_citations((response.choices[0].message.content or "").strip())


_FILE_CITATION = re.compile(r"\[(\d+)\s*†[^\]]*\]")


def _normalize_citations(text: str) -> str:
    """Normalise the citation forms Groq models emit to the plain "[1]" ref ids.

    Order matters: gpt-oss emits CJK brackets around file citations, so the
    brackets are converted first and the "[1†L6-L9]" markers collapsed after.
    """
    text = text.replace("【", "[").replace("】", "]")
    return _FILE_CITATION.sub(r"[\1]", text)


def generate_from_context(question: str, context: str, model: str = settings.llm_model) -> str:
    return _complete(SYSTEM_PROMPT, question, context, model, temperature=0.1)


def generate_from_mixed_context(question: str, context: str, model: str = settings.llm_model) -> str:
    return _complete(MIXED_CONTEXT_PROMPT, question, context, model, temperature=0.1)


def summarize_conversation(
    previous_summary: str,
    transcript: str,
    model: str = settings.llm_model,
) -> str:
    context = (
        f"Previous summary:\n{previous_summary or '(none)'}\n\n"
        f"New turns:\n{transcript}"
    )
    return _complete(MEMORY_SUMMARY_PROMPT, "Update the running summary.", context, model, 0.0)


def extract_memory_items(
    question: str,
    answer: str,
    origin: str,
    model: str = settings.llm_model,
) -> str:
    context = (
        f"Question:\n{question}\n\n"
        f"Answer:\n{answer}\n\n"
        f"Source origin: {origin}"
    )
    return _complete(MEMORY_EXTRACT_PROMPT, "Extract the durable memories.", context, model, 0.0)


def judge_context_sufficiency(question: str, context: str, model: str = settings.llm_model) -> str:
    verdict = _complete(JUDGE_PROMPT, question, context, model, temperature=0.0).strip().upper()
    return "SUFFICIENT" if verdict.startswith("SUFFICIENT") else "INSUFFICIENT"
