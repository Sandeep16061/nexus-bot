import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv(override=True)


@dataclass(frozen=True)
class Settings:
    chroma_persist_dir: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_store")
    chroma_collection_name: str = os.getenv("CHROMA_COLLECTION_NAME", "knowledge_base")
    llm_model: str = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    embedding_model: str = os.getenv(
        "EMBEDDING_MODEL",
        "sentence-transformers/all-MiniLM-L6-v2",
    )
    rerank_model: str = os.getenv(
        "RERANK_MODEL",
        "cross-encoder/ms-marco-MiniLM-L-6-v2",
    )
    device: str = os.getenv("DEVICE", "auto")
    groq_transcription_model: str = os.getenv("GROQ_TRANSCRIPTION_MODEL", "whisper-large-v3")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "150"))
    top_k: int = int(os.getenv("TOP_K", "8"))
    web_search_results: int = int(os.getenv("WEB_SEARCH_RESULTS", "5"))
    rerank_high: float = float(os.getenv("RERANK_HIGH", "0.7"))
    rerank_low: float = float(os.getenv("RERANK_LOW", "0.01"))
    tavily_api_key: str = os.getenv("TAVILY_API_KEY", "")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    memory_db_path: str = os.getenv("MEMORY_DB_PATH", "./memory_store/memory.db")
    short_term_window: int = int(os.getenv("SHORT_TERM_WINDOW", "6"))
    memory_top_k: int = int(os.getenv("MEMORY_TOP_K", "5"))
    memory_enabled: bool = os.getenv("MEMORY_ENABLED", "true").lower() == "true"


settings = Settings()
