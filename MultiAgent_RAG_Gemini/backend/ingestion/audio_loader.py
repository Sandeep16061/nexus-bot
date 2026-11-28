from pathlib import Path
from typing import Any

from openai import OpenAI

from backend.config import settings


def load_audio(path: str) -> list[dict]:
    return transcribe_to_records(path, source_file=Path(path).name)


def transcribe_to_records(
    path: str,
    source_file: str,
    max_chars: int | None = None,
) -> list[dict]:
    transcription = _transcribe(path)
    segments = _extract_segments(transcription)
    if segments:
        return _window_segments(segments, source_file, max_chars or settings.chunk_size)

    text = (getattr(transcription, "text", "") or "").strip()
    if not text:
        return []
    return [{"source_file": source_file, "text": text, "page": "", "timestamp": ""}]


def _transcribe(path: str) -> Any:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to .env before audio/video ingestion.")

    client = OpenAI(
        api_key=settings.groq_api_key,
        base_url="https://api.groq.com/openai/v1",
    )
    with open(path, "rb") as audio_file:
        return client.audio.transcriptions.create(
            model=settings.groq_transcription_model,
            file=audio_file,
            response_format="verbose_json",
            timestamp_granularities=["segment"],
        )


def _extract_segments(transcription: Any) -> list[dict]:
    raw_segments = getattr(transcription, "segments", None) or []
    segments = []
    for segment in raw_segments:
        text = (_seg_get(segment, "text") or "").strip()
        if not text:
            continue
        segments.append({
            "start": float(_seg_get(segment, "start") or 0.0),
            "end": float(_seg_get(segment, "end") or 0.0),
            "text": text,
        })
    return segments


def _seg_get(segment: Any, key: str) -> Any:
    if isinstance(segment, dict):
        return segment.get(key)
    return getattr(segment, key, None)


def _window_segments(segments: list[dict], source_file: str, max_chars: int) -> list[dict]:
    records = []
    buffer: list[str] = []
    buffer_len = 0
    span_start: float | None = None
    span_end = 0.0

    for segment in segments:
        text = segment["text"]
        if buffer and buffer_len + len(text) + 1 > max_chars:
            records.append(_make_record(source_file, span_start, span_end, " ".join(buffer)))
            buffer, buffer_len, span_start = [], 0, None

        if span_start is None:
            span_start = segment["start"]
        span_end = segment["end"]
        buffer.append(text)
        buffer_len += len(text) + 1

    if buffer:
        records.append(_make_record(source_file, span_start, span_end, " ".join(buffer)))
    return records


def _make_record(source_file: str, start: float | None, end: float, text: str) -> dict:
    return {
        "source_file": source_file,
        "text": text,
        "page": "",
        "timestamp": f"{_format_timespan(start or 0.0)}-{_format_timespan(end)}",
    }


def _format_timespan(seconds: float) -> str:
    total = int(round(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
