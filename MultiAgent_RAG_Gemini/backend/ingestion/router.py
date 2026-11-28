from pathlib import Path

from backend.ingestion.audio_loader import load_audio
from backend.ingestion.image_loader import load_image
from backend.ingestion.pdf_loader import load_pdf
from backend.ingestion.video_loader import load_video


PDF_EXTENSIONS = {".pdf"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}


def load_file(path: str) -> tuple[str, list[dict]]:
    extension = Path(path).suffix.lower()

    if extension in PDF_EXTENSIONS:
        return "pdf", load_pdf(path)
    if extension in IMAGE_EXTENSIONS:
        return "image", load_image(path)
    if extension in AUDIO_EXTENSIONS:
        return "audio", load_audio(path)
    if extension in VIDEO_EXTENSIONS:
        return "video", load_video(path)

    raise ValueError(f"Unsupported file type: {extension}")


def supported_extensions() -> set[str]:
    return PDF_EXTENSIONS | IMAGE_EXTENSIONS | AUDIO_EXTENSIONS | VIDEO_EXTENSIONS
