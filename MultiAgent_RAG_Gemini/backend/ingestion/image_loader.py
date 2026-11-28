import os
import shutil
import subprocess
from pathlib import Path

DEFAULT_TESSERACT = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")


def _tesseract_command() -> str:
    """Locate the Tesseract binary.

    PATH changes made after this process started (for example installing Tesseract
    and adding it to the user PATH) are not visible here, so fall back to the
    standard install location instead of failing with FileNotFoundError.
    """
    configured = os.getenv("TESSERACT_CMD", "").strip()
    if configured:
        return configured

    found = shutil.which("tesseract")
    if found:
        return found

    if DEFAULT_TESSERACT.exists():
        return str(DEFAULT_TESSERACT)

    return "tesseract"


def load_image(path: str) -> list[dict]:
    text = _ocr_image(path)
    if not text:
        return []

    return [
        {
            "source_file": Path(path).name,
            "text": text,
            "page": "",
            "timestamp": "",
        }
    ]


def _ocr_image(path: str) -> str:
    result = subprocess.run(
        [_tesseract_command(), path, "stdout", "--psm", "6"],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


if __name__ == "__main__":
    records = load_image("samples/ocr_test_nunnari.png")
    print(records[0]["text"] if records else "No text found")
