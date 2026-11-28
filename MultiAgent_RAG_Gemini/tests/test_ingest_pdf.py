from pathlib import Path

from backend.ingestion import ingest_pdf as ingest_module


class FakeStore:
    def __init__(self):
        self.reset_called = False
        self.chunks = []

    def reset(self):
        self.reset_called = True

    def add_chunks(self, chunks):
        self.chunks.extend(chunks)


def test_pdf_paths_from_args_expands_folders(tmp_path):
    first = tmp_path / "a.pdf"
    second = tmp_path / "b.pdf"
    other = tmp_path / "notes.txt"
    first.touch()
    second.touch()
    other.touch()

    paths = ingest_module._pdf_paths_from_args([str(tmp_path)])

    assert paths == [str(first), str(second)]


def test_ingest_pdfs_reuses_store_and_can_reset(monkeypatch):
    fake_store = FakeStore()
    monkeypatch.setattr(ingest_module, "VectorStore", lambda: fake_store)
    monkeypatch.setattr(ingest_module, "load_pdf", lambda path: [{"source_file": Path(path).name, "page": 1, "text": "hello"}])

    result = ingest_module.ingest_pdfs(["one.pdf", "two.pdf"], reset=True)

    assert fake_store.reset_called is True
    assert result.counts == {"one.pdf": 1, "two.pdf": 1}
    assert result.errors == {}
    assert result.total_chunks == 2
    assert len(fake_store.chunks) == 2


def test_ingest_pdfs_isolates_per_file_failures(monkeypatch):
    fake_store = FakeStore()
    monkeypatch.setattr(ingest_module, "VectorStore", lambda: fake_store)

    def fake_load(path):
        if path == "bad.pdf":
            raise ValueError("corrupt pdf")
        return [{"source_file": Path(path).name, "page": 1, "text": "hello"}]

    monkeypatch.setattr(ingest_module, "load_pdf", fake_load)

    result = ingest_module.ingest_pdfs(["good.pdf", "bad.pdf", "also_good.pdf"])

    assert result.counts == {"good.pdf": 1, "also_good.pdf": 1}
    assert "bad.pdf" in result.errors
    assert "corrupt pdf" in result.errors["bad.pdf"]
    assert result.total_chunks == 2
