import argparse
from dataclasses import dataclass, field
from pathlib import Path

from backend.config import settings
from backend.ingestion.router import load_file, supported_extensions
from backend.processing.chunker import chunk_records
from backend.store.vector_store import VectorStore


@dataclass
class BatchResult:
    counts: dict[str, int] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)

    @property
    def total_chunks(self) -> int:
        return sum(self.counts.values())


def ingest_file(path: str, store: VectorStore | None = None) -> int:
    modality, records = load_file(path)
    chunks = chunk_records(
        records,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        modality=modality,
    )
    store = store or VectorStore()
    store.add_chunks(chunks)
    return len(chunks)


def ingest_files(paths: list[str], reset: bool = False) -> BatchResult:
    store = VectorStore()
    if reset:
        store.reset()

    result = BatchResult()
    for path in paths:
        try:
            result.counts[path] = ingest_file(path, store=store)
        except Exception as exc:
            result.errors[path] = f"{type(exc).__name__}: {exc}"
    return result


def file_paths_from_args(paths: list[str]) -> list[str]:
    extensions = supported_extensions()
    file_paths = []
    for raw_path in paths:
        path = Path(raw_path)
        if path.is_dir():
            file_paths.extend(
                str(item)
                for item in sorted(path.iterdir())
                if item.is_file() and item.suffix.lower() in extensions
            )
        else:
            file_paths.append(str(path))
    return file_paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest supported files into ChromaDB.")
    parser.add_argument("paths", nargs="*", default=["samples"], help="Files or folders to ingest.")
    parser.add_argument("--reset", action="store_true", help="Clear the Chroma collection before ingesting.")
    args = parser.parse_args()

    paths = file_paths_from_args(args.paths)
    if not paths:
        raise SystemExit("No supported files found.")

    result = ingest_files(paths, reset=args.reset)
    for path, chunk_count in result.counts.items():
        print(f"{path}: stored {chunk_count} chunks")
    for path, error in result.errors.items():
        print(f"{path}: FAILED ({error})")
    print(f"Total chunks stored this run: {result.total_chunks}")
    if result.errors:
        print(f"Failed files: {len(result.errors)}")
