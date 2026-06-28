<div align="center">

# 🎙️ meeting-notes — audio → structured notes, in seconds

**Drop in a meeting or podcast recording. Get back a clean Markdown brief: summary, decisions, owner-tagged action items, chapter markers and a timestamped transcript.** Powered by Groq Whisper + LLM.

[![CI](https://github.com/qazasd2518995/groq-meeting-notes/actions/workflows/ci.yml/badge.svg)](https://github.com/qazasd2518995/groq-meeting-notes/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Groq](https://img.shields.io/badge/ASR-Whisper--large--v3-orange)

</div>

---

`meeting-notes` is a small **Speech & Language Processing** pipeline. It transcribes audio with **Whisper-large-v3** on Groq (sub-real-time), then uses an LLM in **JSON mode** to extract structured notes that are *grounded in the transcript* — it won't invent owners or dates that weren't said.

## ✨ What you get

From a single audio file:

- 📝 **Executive summary** — 2-4 sentences.
- 🔑 **Key points & decisions** — only what was actually decided.
- ✅ **Action items** — as a table with **owner** and **due date** when stated.
- 🔖 **Chapter markers** — jump points with `mm:ss` timestamps.
- 🕓 **Timestamped transcript** — every line linked to a moment.

## 🎬 Demo

```bash
$ meeting-notes samples/sample_meeting.wav
```

```markdown
# Quarterly Budget Review Meeting
*Duration: 0m 11s · Language: English*

## Summary
The meeting started with the quarterly budget review. It was decided to
increase the marketing spend. An action item was assigned to prepare a report.

## Decisions
- Increase marketing spend by 10%

## Action Items
| Task               | Owner | Due    |
|--------------------|-------|--------|
| Prepare the report | Sarah | Friday |

## Full Transcript
[00:00] Hello team, let's start the meeting.
[00:05] We decided to increase the marketing spend by 10%.
[00:08] Action item, Sarah will prepare the report by Friday.
```

## 🏗️ Pipeline

```
  audio (wav/mp3/m4a/…)
        │
        ▼
  ┌─────────────────────────┐   Groq Whisper-large-v3
  │  transcribe()           │   → text + timestamped segments
  └───────────┬─────────────┘
              ▼
  ┌─────────────────────────┐   Groq llama-3.3-70b (JSON mode)
  │  summarize()            │   → title / summary / decisions /
  └───────────┬─────────────┘     action items (grounded only)
              ▼
  ┌─────────────────────────┐
  │  render_markdown()      │   → shareable brief + chapters
  └─────────────────────────┘
```

## 🚀 Quickstart

```bash
git clone https://github.com/qazasd2518995/groq-meeting-notes.git
cd groq-meeting-notes

python -m venv venv && source venv/bin/activate
pip install -e .

cp .env.example .env        # paste your Groq key (https://console.groq.com/keys)

# Try it on the bundled sample
meeting-notes samples/sample_meeting.wav

# Save to a file, force a language
meeting-notes call.mp3 -o notes.md --language en
```

### REST API

```bash
uvicorn meetingnotes.api:app --reload
curl -F "file=@samples/sample_meeting.wav" localhost:8000/notes
```

Swagger UI at **http://localhost:8000/docs**.

### Python

```python
from meetingnotes import process_audio

result = process_audio("standup.m4a")
print(result.notes.action_items)
print(result.to_markdown())
```

## ⚙️ Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | — | **required** |
| `MN_ASR_MODEL` | `whisper-large-v3` | use `…-v3-turbo` for speed |
| `MN_CHAT_MODEL` | `llama-3.3-70b-versatile` | notes-writing model |

## 🧪 Tests

```bash
pip install -e . pytest
pytest -q     # 4 tests, network mocked — no API key required
```

## 🗂️ Layout

```
meetingnotes/
  transcribe.py   Groq Whisper → text + timestamped segments
  summarize.py    LLM JSON-mode → structured notes (+ chapter heuristic)
  pipeline.py     orchestration + Markdown rendering
  cli.py          `meeting-notes <audio>`
  api.py          FastAPI upload endpoint
tests/            unit tests (network mocked)
samples/          a tiny sample recording
```

## 📋 Roadmap

- [ ] Speaker diarization ("who said what")
- [ ] Long-recording chunking (>25 MB) with stitched timestamps
- [ ] Export to Notion / Markdown / `.ics` for action items
- [ ] Streaming/live transcription

## 📄 License

MIT © Justin
