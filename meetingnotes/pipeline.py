"""End-to-end: audio file → transcript → structured notes → Markdown."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .summarize import MeetingNotes, summarize
from .transcribe import Transcript, transcribe


@dataclass
class Result:
    transcript: Transcript
    notes: MeetingNotes

    def to_markdown(self) -> str:
        return render_markdown(self.notes, self.transcript)


def process_audio(audio_path: str | Path, *, language: str | None = None) -> Result:
    """Transcribe an audio file and generate structured meeting notes."""
    transcript = transcribe(audio_path, language=language)
    notes = summarize(transcript)
    return Result(transcript=transcript, notes=notes)


def render_markdown(notes: MeetingNotes, transcript: Transcript) -> str:
    lines: list[str] = [f"# {notes.title}", ""]
    mins = int(transcript.duration // 60)
    secs = int(transcript.duration % 60)
    lines.append(f"*Duration: {mins}m {secs}s · Language: {transcript.language}*")
    lines += ["", "## Summary", "", notes.summary, ""]

    if notes.key_points:
        lines.append("## Key Points")
        lines += [f"- {p}" for p in notes.key_points]
        lines.append("")
    if notes.decisions:
        lines.append("## Decisions")
        lines += [f"- {d}" for d in notes.decisions]
        lines.append("")
    if notes.action_items:
        lines.append("## Action Items")
        lines.append("")
        lines.append("| Task | Owner | Due |")
        lines.append("|------|-------|-----|")
        for a in notes.action_items:
            lines.append(f"| {a.task} | {a.owner or '—'} | {a.due or '—'} |")
        lines.append("")
    if notes.chapters:
        lines.append("## Chapters")
        lines += [f"- `{c['timestamp']}` {c['title']}" for c in notes.chapters]
        lines.append("")

    lines += ["## Full Transcript", "", "```", transcript.with_timestamps(), "```"]
    return "\n".join(lines)
