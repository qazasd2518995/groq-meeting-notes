"""CLI: turn an audio recording into Markdown meeting notes.

    python -m meetingnotes.cli samples/sample_meeting.wav
    python -m meetingnotes.cli call.mp3 -o notes.md --language en
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .pipeline import process_audio


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="meeting-notes",
        description="Transcribe audio with Whisper and generate structured meeting notes via Groq.",
    )
    parser.add_argument("audio", help="path to an audio file (wav/mp3/m4a/flac/...)")
    parser.add_argument("-o", "--output", help="write Markdown notes to this file")
    parser.add_argument("--language", help="ISO code to skip auto-detection (e.g. en, zh)")
    parser.add_argument("--version", action="version", version=f"meeting-notes {__version__}")
    args = parser.parse_args(argv)

    if not Path(args.audio).exists():
        print(f"Error: file not found: {args.audio}", file=sys.stderr)
        sys.exit(1)

    print(f"Transcribing {args.audio} ...", file=sys.stderr)
    result = process_audio(args.audio, language=args.language)
    md = result.to_markdown()

    if args.output:
        Path(args.output).write_text(md, encoding="utf-8")
        print(f"Notes written to {args.output}", file=sys.stderr)
    else:
        print(md)


if __name__ == "__main__":
    main()
