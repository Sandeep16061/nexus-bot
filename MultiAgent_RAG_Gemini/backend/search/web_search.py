from typing import Any

from tavily import TavilyClient

from backend.config import settings


def search_web(query: str, max_results: int = settings.web_search_results) -> list[dict[str, Any]]:
    if not settings.tavily_api_key:
        raise RuntimeError("TAVILY_API_KEY is missing. Add it to .env before using web fallback.")

    client = TavilyClient(api_key=settings.tavily_api_key)
    response = client.search(
        query=query,
        max_results=max_results,
        search_depth="basic",
        include_answer=False,
    )

    return [
        {
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "content": result.get("content", ""),
            "score": result.get("score"),
        }
        for result in response.get("results", [])
    ]
