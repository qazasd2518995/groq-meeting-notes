"""Tests for rendering + chapter logic. No network — transcribe/LLM are mocked."""
from meetingnotes.transcribe import Transcript, Segment
from meetingnotes.summarize import MeetingNotes, ActionItem, _make_chapters
from meetingnotes.pipeline import render_markdown


def _transcript() -> Transcript:
    segs = [
        Segment(0.0, 5.0, "Welcome to the planning meeting."),
        Segment(5.0, 130.0, "Let's talk about the roadmap."),
        Segment(130.0, 200.0, "Now the budget."),
    ]
    return Transcript(text="...", language="English", duration=200.0, segments=segs)


def test_chapters_every_two_minutes():
    chapters = _make_chapters(_transcript(), every_seconds=120)
    # marks at ~0s and ~130s (first segment past the 120s gate)
    assert len(chapters) == 2
    assert chapters[0]["timestamp"] == "00:00"


def test_segment_timestamp_formatting():
    assert Segment(0, 1, "x").timestamp == "00:00"
    assert Segment(75, 80, "x").timestamp == "01:15"
    assert Segment(3661, 3662, "x").timestamp == "01:01:01"


def test_render_markdown_has_all_sections():
    notes = MeetingNotes(
        title="Planning Meeting",
        summary="We planned things.",
        key_points=["Roadmap reviewed"],
        decisions=["Increase marketing spend by 10%"],
        action_items=[ActionItem(task="Prepare report", owner="Sarah", due="Friday")],
        chapters=[{"timestamp": "00:00", "title": "Welcome"}],
    )
    md = render_markdown(notes, _transcript())
    assert "# Planning Meeting" in md
    assert "## Action Items" in md
    assert "| Prepare report | Sarah | Friday |" in md
    assert "## Decisions" in md
    assert "Increase marketing spend" in md
    assert "## Full Transcript" in md
