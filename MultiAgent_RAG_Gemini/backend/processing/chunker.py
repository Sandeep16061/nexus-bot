import hashlib
from datetime import datetime, timezone

from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_records(
    records: list[dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
    modality: str = "pdf",
) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    chunks = []
    ingested_at = datetime.now(timezone.utc).isoformat()
    for rec in records:
        source_file = rec["source_file"]
        page = rec.get("page", "")
        timestamp = rec.get("timestamp", "")
        for index, piece in enumerate(splitter.split_text(rec["text"])):
            chunks.append({
                "chunk_id": _chunk_id(source_file, modality, page, timestamp, index, piece),
                "source_file": source_file,
                "modality": modality,
                "page": page,
                "timestamp": timestamp,
                "ingested_at": ingested_at,
                "text": piece,
            })
    return chunks


def _chunk_id(
    source_file: str,
    modality: str,
    page: object,
    timestamp: object,
    index: int,
    text: str,
) -> str:
    key = "\x00".join([source_file, modality, str(page), str(timestamp), str(index), text])
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def chunk_pages(
    records: list[dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
    modality: str = "pdf",
) -> list[dict]:
    return chunk_records(
        records,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        modality=modality,
    )


if __name__ == "__main__":
    from backend.config import settings
    from backend.ingestion.pdf_loader import load_pdf

    pages = load_pdf("samples/Nunnari_Labs.pdf")
    chunks = chunk_pages(
        pages,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    print(f"{len(pages)} pages -> {len(chunks)} chunks")
    print(chunks[0])
