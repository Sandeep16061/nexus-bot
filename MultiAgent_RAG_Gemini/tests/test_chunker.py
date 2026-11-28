from backend.processing.chunker import chunk_pages, chunk_records
from backend.store.vector_store import VectorStore


def test_chunk_ids_are_deterministic_for_identical_content():
    record = [{"source_file": "paper.pdf", "page": 3, "text": "alpha beta gamma delta"}]
    first = chunk_records(record, chunk_size=10, chunk_overlap=0)
    second = chunk_records(record, chunk_size=10, chunk_overlap=0)

    assert [c["chunk_id"] for c in first] == [c["chunk_id"] for c in second]


def test_chunk_ids_distinguish_repeated_text_within_a_record():
    chunks = chunk_records(
        [{"source_file": "paper.pdf", "page": 1, "text": "repeat\n\nrepeat"}],
        chunk_size=10,
        chunk_overlap=0,
    )

    ids = [c["chunk_id"] for c in chunks]
    assert len(ids) == len(set(ids))


def test_chunk_pages_preserves_pdf_page_metadata():
    chunks = chunk_pages(
        [{"source_file": "paper.pdf", "page": 3, "text": "alpha beta gamma"}],
        chunk_size=50,
        chunk_overlap=0,
    )

    assert len(chunks) == 1
    assert chunks[0]["source_file"] == "paper.pdf"
    assert chunks[0]["modality"] == "pdf"
    assert chunks[0]["page"] == 3
    assert chunks[0]["timestamp"] == ""
    assert chunks[0]["chunk_id"]
    assert chunks[0]["ingested_at"]


def test_chunk_records_supports_timestamp_modalities():
    chunks = chunk_records(
        [
            {
                "source_file": "lecture.mp3",
                "timestamp": "00:00:10-00:00:20",
                "text": "retrieval augmented generation explanation",
            }
        ],
        chunk_size=80,
        chunk_overlap=0,
        modality="audio",
    )

    assert len(chunks) == 1
    assert chunks[0]["modality"] == "audio"
    assert chunks[0]["page"] == ""
    assert chunks[0]["timestamp"] == "00:00:10-00:00:20"


def test_vector_store_metadata_replaces_none_with_empty_string():
    metadata = VectorStore._metadata_from_chunk(
        {
            "source_file": "image.png",
            "modality": "image",
            "chunk_id": "abc",
            "page": None,
            "timestamp": None,
            "ingested_at": "2026-06-09T00:00:00+00:00",
            "text": "leaf spot",
        }
    )

    assert metadata["page"] == ""
    assert metadata["timestamp"] == ""
