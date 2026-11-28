import argparse
from pathlib import Path

from backend.config import settings
from backend.ingestion.ingest_file import BatchResult
from backend.ingestion.pdf_loader import load_pdf
from backend.processing.chunker import chunk_pages
from backend.store.vector_store import VectorStore


def ingest_pdf(path: str, store: VectorStore | None = None) -> int:
    pages = load_pdf(path)
    chunks = chunk_pages(
        pages,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        modality="pdf",
    )
    store = store or VectorStore()
    store.add_chunks(chunks)
    return len(chunks)


def ingest_pdfs(paths: list[str], reset: bool = False) -> BatchResult:
    store = VectorStore()
    if reset:
        store.reset()

    result = BatchResult()
    for path in paths:
        try:
            result.counts[path] = ingest_pdf(path, store=store)
        except Exception as exc:
            result.errors[path] = f"{type(exc).__name__}: {exc}"
    return result


def _pdf_paths_from_args(paths: list[str]) -> list[str]:
    pdf_paths = []
    for raw_path in paths:
        path = Path(raw_path)
        if path.is_dir():
            pdf_paths.extend(str(item) for item in sorted(path.glob("*.pdf")))
        else:
            pdf_paths.append(str(path))
    return pdf_paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest one or more PDFs into ChromaDB.")
    parser.add_argument("paths", nargs="*", default=["samples"], help="PDF files or folders containing PDFs.")
    parser.add_argument("--reset", action="store_true", help="Clear the Chroma collection before ingesting.")
    args = parser.parse_args()

    pdf_paths = _pdf_paths_from_args(args.paths)
    if not pdf_paths:
        raise SystemExit("No PDF files found.")

    result = ingest_pdfs(pdf_paths, reset=args.reset)
    for path, chunk_count in result.counts.items():
        print(f"{path}: stored {chunk_count} chunks")
    for path, error in result.errors.items():
        print(f"{path}: FAILED ({error})")
    print(f"Total chunks stored this run: {result.total_chunks}")
    if result.errors:
        print(f"Failed files: {len(result.errors)}")
