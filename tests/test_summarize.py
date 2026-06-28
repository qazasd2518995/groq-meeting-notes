"""Test the summarize() wiring with the LLM mocked out.

Note: ``meetingnotes/__init__.py`` re-exports the ``summarize`` *function*, which
shadows the ``summarize`` *submodule* in the package namespace. So we import the
submodule explicitly via importlib and patch the LLM by its dotted path.
"""
import importlib

from meetingnotes.transcribe import Transcript, Segment

summ = importlib.import_module("meetingnotes.summarize")


def test_summarize_parses_llm_json(monkeypatch):
    fake = {
        "title": "Quarterly Budget Review",
        "summary": "The team reviewed the budget and agreed on changes.",
        "key_points": ["Budget reviewed", "Marketing discussed"],
        "decisions": ["Increase marketing spend by 10%"],
        "action_items": [
            {"task": "Prepare report", "owner": "Sarah", "due": "Friday"},
            {"task": "", "owner": None, "due": None},  # should be filtered out
        ],
    }
    monkeypatch.setattr(summ.llm, "chat_json", lambda *a, **k: fake)

    t = Transcript(
        text="Hello team, budget review, Sarah prepares report by Friday.",
        language="English",
        duration=12.0,
        segments=[Segment(0, 12, "Hello team, budget review.")],
    )
    notes = summ.summarize(t)
    assert notes.title == "Quarterly Budget Review"
    assert len(notes.action_items) == 1  # empty task filtered
    assert notes.action_items[0].owner == "Sarah"
    assert "Increase marketing spend by 10%" in notes.decisions
