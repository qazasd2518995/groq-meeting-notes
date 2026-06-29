# meetingnotes

[![CI](https://github.com/qazasd2518995/meetingnotes/actions/workflows/ci.yml/badge.svg)](https://github.com/qazasd2518995/meetingnotes/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A speech-and-language pipeline that transcribes meeting or podcast audio with Whisper (via Groq) and uses an LLM in JSON mode to produce structured notes: summary, key points, decisions, owner-tagged action items, chapter markers, and a timestamped transcript.

The notes are grounded in the transcript. The model is instructed to use only information present in the audio and to leave owners and due dates null when they are not stated, rather than inventing them.

## Features

- Transcription with Whisper-large-v3 through the Groq API, returning both full text and timestamped segments.
- Structured note generation via an LLM in JSON mode: title, executive summary, key points, decisions, and action items.
- Action items captured as a table with owner and due date when those are stated in the transcript.
- Coarse chapter markers generated from segment timestamps (one roughly every two minutes), with no extra model call.
- A timestamped transcript where each line is linked to a moment in the recording.
- Markdown rendering of the complete brief.
- Library API, command-line interface, and a FastAPI HTTP endpoint.

## How it works

```
  audio (wav/mp3/m4a/...)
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

`transcribe()` posts the audio to the Groq Whisper endpoint and returns the text plus timestamped segments. `summarize()` sends the transcript to the chat model with `response_format=json_object` and parses the result into typed note objects; chapter markers are derived from the segment timestamps without an additional model call. `render_markdown()` assembles the notes and transcript into a single Markdown document.

## Installation

```bash
git clone https://github.com/qazasd2518995/meetingnotes.git
cd meetingnotes

python -m venv venv && source venv/bin/activate
pip install -e .

cp .env.example .env        # add your Groq key (https://console.groq.com/keys)
```

A Groq API key is required. See [Configuration](#configuration).

## Usage

### CLI

```bash
# Run on the bundled sample
meeting-notes samples/sample_meeting.wav

# Write Markdown to a file and force a language
meeting-notes call.mp3 -o notes.md --language en
```

Example output:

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

### Library

```python
from meetingnotes import process_audio

result = process_audio("standup.m4a")
print(result.notes.action_items)
print(result.to_markdown())
```

### HTTP API

```bash
uvicorn meetingnotes.api:app --reload
curl -F "file=@samples/sample_meeting.wav" localhost:8000/notes
```

Interactive API documentation is served at http://localhost:8000/docs.

## Configuration

Configuration is read from the environment (a `.env` file is loaded if present).

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | (none) | Required. Groq API key. |
| `GROQ_BASE_URL` | `https://api.groq.com/openai/v1` | Base URL for the Groq API. |
| `MN_ASR_MODEL` | `whisper-large-v3` | Transcription model; use `whisper-large-v3-turbo` for speed. |
| `MN_CHAT_MODEL` | `llama-3.3-70b-versatile` | Model that writes the structured notes. |

## Testing

```bash
pip install -e . pytest
pytest -q
```

The test suite runs offline: transcription and LLM calls are mocked, so no API key is required.

## Project layout

```
meetingnotes/
  config.py       environment-driven settings
  transcribe.py   Groq Whisper to text + timestamped segments
  llm.py          Groq chat client with JSON mode
  summarize.py    LLM JSON mode to structured notes (+ chapter heuristic)
  pipeline.py     orchestration and Markdown rendering
  cli.py          meeting-notes <audio>
  api.py          FastAPI upload endpoint
tests/            unit tests (network mocked)
samples/          a small sample recording
```

## License

MIT
