"""Turn a transcript into structured meeting notes using Groq JSON-mode."""
from __future__ import annotations

from dataclasses import dataclass, field

from . import llm
from .transcribe import Transcript


@dataclass
class ActionItem:
    task: str
    owner: str | None = None
    due: str | None = None


@dataclass
class MeetingNotes:
    title: str
    summary: str
    key_points: list[str] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    action_items: list[ActionItem] = field(default_factory=list)
    chapters: list[dict] = field(default_factory=list)  # {timestamp, title}


_SYSTEM = """You are an expert meeting-notes assistant. Given a meeting transcript,
produce concise, accurate structured notes. Only use information present in the
transcript — never invent owners, dates or decisions. Respond as a JSON object with
exactly these keys:
{
  "title": "a short descriptive meeting title",
  "summary": "2-4 sentence executive summary",
  "key_points": ["..."],
  "decisions": ["explicit decisions that were made"],
  "action_items": [{"task": "...", "owner": "name or null", "due": "date/phrase or null"}]
}
If a section has nothing, return an empty list. Owners/dues must be null if unstated."""


def summarize(transcript: Transcript) -> MeetingNotes:
    """Generate structured notes + naive chapter markers from a transcript."""
    user = (
        f"Transcript (language: {transcript.language}, duration: {int(transcript.duration)}s):\n\n"
        f"{transcript.text}"
    )
    data = llm.chat_json(
        [{"role": "system", "content": _SYSTEM}, {"role": "user", "content": user}]
    )

    actions = [
        ActionItem(task=a.get("task", ""), owner=a.get("owner"), due=a.get("due"))
        for a in data.get("action_items", [])
        if a.get("task")
    ]
    return MeetingNotes(
        title=data.get("title", "Meeting Notes"),
        summary=data.get("summary", ""),
        key_points=[p for p in data.get("key_points", []) if p],
        decisions=[d for d in data.get("decisions", []) if d],
        action_items=actions,
        chapters=_make_chapters(transcript),
    )


def _make_chapters(transcript: Transcript, every_seconds: int = 120) -> list[dict]:
    """Coarse chapter markers: one every ~2 minutes, labelled by its first line.

    A cheap, transcript-only heuristic — no extra LLM call. Good enough to jump
    around a recording, and clearly documented as approximate.
    """
    chapters, next_mark = [], 0.0
    for seg in transcript.segments:
        if seg.start >= next_mark:
            chapters.append({"timestamp": seg.timestamp, "title": seg.text.strip()[:60]})
            next_mark = seg.start + every_seconds
    return chapters
