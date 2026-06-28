"""FastAPI server: upload audio, get structured meeting notes back.

    uvicorn meetingnotes.api:app --reload
"""
from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel

from . import __version__
from .pipeline import process_audio

app = FastAPI(
    title="meeting-notes API",
    version=__version__,
    description="Upload meeting audio → Whisper transcript → structured notes (Groq).",
)


class ActionItemOut(BaseModel):
    task: str
    owner: str | None = None
    due: str | None = None


class NotesOut(BaseModel):
    title: str
    summary: str
    key_points: list[str]
    decisions: list[str]
    action_items: list[ActionItemOut]
    chapters: list[dict]
    language: str
    duration: float
    markdown: str


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/notes", response_model=NotesOut)
async def make_notes(file: UploadFile = File(...), language: str | None = None) -> NotesOut:
    suffix = Path(file.filename or "audio.wav").suffix or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
        tmp.write(await file.read())
        tmp.flush()
        try:
            result = process_audio(tmp.name, language=language)
        except Exception as exc:  # surface transcription/LLM errors cleanly
            raise HTTPException(status_code=502, detail=f"Processing failed: {exc}") from exc

    n = result.notes
    return NotesOut(
        title=n.title,
        summary=n.summary,
        key_points=n.key_points,
        decisions=n.decisions,
        action_items=[ActionItemOut(**a.__dict__) for a in n.action_items],
        chapters=n.chapters,
        language=result.transcript.language,
        duration=result.transcript.duration,
        markdown=result.to_markdown(),
    )
