import glob
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from backend.ingestion.audio_loader import transcribe_to_records


def load_video(path: str) -> list[dict]:
    with tempfile.NamedTemporaryFile(suffix=".wav") as audio_file:
        _extract_audio(path, audio_file.name)
        return transcribe_to_records(audio_file.name, source_file=Path(path).name)


def _ffmpeg_command() -> str:
    """Locate ffmpeg, tolerating a PATH that predates the install."""
    configured = os.getenv("FFMPEG_CMD", "").strip()
    if configured:
        return configured

    found = shutil.which("ffmpeg")
    if found:
        return found

    patterns = (
        os.path.expandvars(
            r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin\ffmpeg.exe"
        ),
        r"C:\ffmpeg\bin\ffmpeg.exe",
    )
    for pattern in patterns:
        matches = sorted(glob.glob(pattern), reverse=True)
        if matches:
            return matches[0]

    return "ffmpeg"


def _extract_audio(video_path: str, audio_path: str) -> None:
    subprocess.run(
        [
            _ffmpeg_command(),
            "-y",
            "-i",
            video_path,
            "-vn",
            "-acodec",
            "pcm_s16le",
            "-ar",
            "16000",
            "-ac",
            "1",
            audio_path,
        ],
        check=True,
        capture_output=True,
        text=True,
    )
