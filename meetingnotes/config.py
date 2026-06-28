"""Environment-driven configuration."""
from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass


@dataclass(frozen=True)
class Settings:
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_base_url: str = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")

    # whisper-large-v3 (best accuracy) or whisper-large-v3-turbo (faster/cheaper).
    asr_model: str = os.getenv("MN_ASR_MODEL", "whisper-large-v3")
    # LLM that writes the structured notes.
    chat_model: str = os.getenv("MN_CHAT_MODEL", "llama-3.3-70b-versatile")

    def require_key(self) -> str:
        if not self.groq_api_key:
            raise RuntimeError(
                "GROQ_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        return self.groq_api_key


settings = Settings()
