"""Audio transcription via Groq's Whisper endpoint.

Returns both the full text and timestamped segments so we can build chapter
markers and link action items back to a moment in the recording.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import requests

from .config import settings


@dataclass
class Segment:
    start: float
    end: float
    text: str

    @property
    def timestamp(self) -> str:
        m, s = divmod(int(self.start), 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


@dataclass
class Transcript:
    text: str
    language: str
    duration: float
    segments: list[Segment]

    def with_timestamps(self) -> str:
        """Render the transcript as `[mm:ss] text` lines."""
        return "\n".join(f"[{seg.timestamp}] {seg.text.strip()}" for seg in self.segments)


def transcribe(audio_path: str | Path, *, language: str | None = None) -> Transcript:
    """Transcribe an audio file with Groq Whisper.

    Supports wav/mp3/m4a/flac/ogg/webm and more (whatever Whisper accepts).
    """
    audio_path = Path(audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(audio_path)

    url = f"{settings.groq_base_url}/audio/transcriptions"
    data = {"model": settings.asr_model, "response_format": "verbose_json"}
    if language:
        data["language"] = language

    with audio_path.open("rb") as fh:
        resp = requests.post(
            url,
            headers={"Authorization": f"Bearer {settings.require_key()}"},
            files={"file": (audio_path.name, fh)},
            data=data,
            timeout=300,
        )
    resp.raise_for_status()
    payload = resp.json()

    segments = [
        Segment(start=s.get("start", 0.0), end=s.get("end", 0.0), text=s.get("text", ""))
        for s in payload.get("segments", [])
    ]
    return Transcript(
        text=payload.get("text", "").strip(),
        language=payload.get("language", "unknown"),
        duration=float(payload.get("duration", 0.0)),
        segments=segments,
    )
