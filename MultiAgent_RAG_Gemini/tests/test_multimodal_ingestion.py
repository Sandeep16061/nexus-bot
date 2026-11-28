from backend.ingestion import ingest_file as ingest_module
from backend.ingestion.audio_loader import _format_timespan, _window_segments
from backend.ingestion.router import load_file, supported_extensions


class FakeStore:
    def __init__(self):
        self.chunks = []

    def add_chunks(self, chunks):
        self.chunks.extend(chunks)


def test_supported_extensions_include_required_modalities():
    extensions = supported_extensions()

    assert ".pdf" in extensions
    assert ".png" in extensions
    assert ".mp3" in extensions
    assert ".mp4" in extensions


def test_router_dispatches_by_extension(monkeypatch):
    monkeypatch.setattr("backend.ingestion.router.load_pdf", lambda path: [{"source_file": "a.pdf", "text": "pdf"}])
    monkeypatch.setattr("backend.ingestion.router.load_image", lambda path: [{"source_file": "a.png", "text": "image"}])
    monkeypatch.setattr("backend.ingestion.router.load_audio", lambda path: [{"source_file": "a.mp3", "text": "audio"}])
    monkeypatch.setattr("backend.ingestion.router.load_video", lambda path: [{"source_file": "a.mp4", "text": "video"}])

    assert load_file("a.pdf")[0] == "pdf"
    assert load_file("a.png")[0] == "image"
    assert load_file("a.mp3")[0] == "audio"
    assert load_file("a.mp4")[0] == "video"


def test_ingest_file_uses_modality_from_router(monkeypatch):
    fake_store = FakeStore()
    monkeypatch.setattr(
        ingest_module,
        "load_file",
        lambda path: ("image", [{"source_file": "ocr.png", "text": "Nunnari OCR text"}]),
    )

    count = ingest_module.ingest_file("ocr.png", store=fake_store)

    assert count == 1
    assert fake_store.chunks[0]["modality"] == "image"
    assert fake_store.chunks[0]["source_file"] == "ocr.png"


def test_format_timespan():
    assert _format_timespan(0) == "00:00:00"
    assert _format_timespan(72) == "00:01:12"
    assert _format_timespan(3661) == "01:01:01"


def test_window_segments_groups_and_stamps():
    segments = [
        {"start": 0.0, "end": 5.0, "text": "alpha"},
        {"start": 5.0, "end": 10.0, "text": "beta"},
        {"start": 10.0, "end": 72.0, "text": "gamma"},
    ]

    records = _window_segments(segments, source_file="lecture.mp3", max_chars=11)

    assert [r["text"] for r in records] == ["alpha beta", "gamma"]
    assert records[0]["timestamp"] == "00:00:00-00:00:10"
    assert records[1]["timestamp"] == "00:00:10-00:01:12"
    assert all(r["source_file"] == "lecture.mp3" and r["page"] == "" for r in records)


def test_window_segments_keeps_oversized_segment_as_one_record():
    segments = [{"start": 0.0, "end": 3.0, "text": "x" * 50}]

    records = _window_segments(segments, source_file="clip.mp4", max_chars=10)

    assert len(records) == 1
    assert records[0]["text"] == "x" * 50
    assert records[0]["timestamp"] == "00:00:00-00:00:03"
