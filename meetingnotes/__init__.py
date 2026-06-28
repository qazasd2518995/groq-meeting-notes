"""meetingnotes — turn meeting/podcast audio into structured notes with Groq.

    from meetingnotes import transcribe, summarize, process_audio
"""
from .transcribe import transcribe, Transcript
from .summarize import summarize, MeetingNotes
from .pipeline import process_audio

__all__ = ["transcribe", "Transcript", "summarize", "MeetingNotes", "process_audio"]
__version__ = "0.1.0"
