from typing import Any


METADATA_KEYS = (
    "source_file",
    "modality",
    "chunk_id",
    "page",
    "timestamp",
    "ingested_at",
)


def metadata_from_chunk(chunk: dict[str, Any]) -> dict[str, str | int | float | bool]:
    metadata = {}
    for key in METADATA_KEYS:
        value = chunk.get(key, "")
        if value is None:
            value = ""
        metadata[key] = value
    return metadata
