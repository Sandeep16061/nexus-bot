import fitz
from pathlib import Path


def load_pdf(path: str) -> list[dict]:
    source_file = Path(path).name
    records = []

    doc = fitz.open(path)
    try:
        for i in range(len(doc)):
            page = doc[i]
            text = page.get_text().strip()
            if not text:
                continue
            records.append({
                "source_file": source_file,
                "page": i + 1,
                "text": text,
            })
    finally:
        doc.close()

    return records


if __name__ == "__main__":
    recs = load_pdf("samples/Nunnari_Labs.pdf")
    print(f"{len(recs)} pages extracted")
    print(recs[0]["text"][:300])
