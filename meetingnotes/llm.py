"""Minimal Groq chat client with optional JSON-mode for structured output."""
from __future__ import annotations

import json
import time

import requests

from .config import settings


class GroqError(RuntimeError):
    pass


def chat_json(messages: list[dict], *, model: str | None = None, max_tokens: int = 2048,
              max_retries: int = 3) -> dict:
    """Call Groq with response_format=json_object and parse the result."""
    url = f"{settings.groq_base_url}/chat/completions"
    payload = {
        "model": model or settings.chat_model,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    headers = {
        "Authorization": f"Bearer {settings.require_key()}",
        "Content-Type": "application/json",
    }

    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=120)
            if resp.status_code in (429, 500, 502, 503):
                raise GroqError(f"transient {resp.status_code}")
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            return json.loads(content)
        except (requests.RequestException, GroqError, json.JSONDecodeError) as exc:
            last_err = exc
            if attempt < max_retries - 1:
                time.sleep(2**attempt)
    raise GroqError(f"Groq JSON request failed after {max_retries} attempts: {last_err}")
