"""Speech adapters. No server engine is bundled; connect one here."""
from pathlib import Path

from app.core.config import get_settings
from app.utils.errors import AppError


def synthesize(text: str) -> dict:
    return {"text": text, "audio_url": None, "model_status": "not_connected",
            "fallback": "browser_speech_synthesis", "lang": "ar-SA"}


def transcribe(media: Path) -> dict:
    if get_settings().app_mode == "demo":
        return {"text": "هذا نص تجريبي", "is_demo": True, "model_status": "not_connected"}
    raise AppError(503, "model_unavailable", "No speech-to-text engine is connected")
