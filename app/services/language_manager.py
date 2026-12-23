"""Supported languages and their model status."""
from app.core.config import get_settings
from app.services.recognition import ADAPTERS

LANGUAGES = {
    "SSL": ("Saudi Sign Language", "لغة الإشارة السعودية"),
    "ASL": ("American Sign Language", "لغة الإشارة الأمريكية"),
    "IS": ("International Sign", "الإشارة الدولية"),
}


def list_languages() -> list[dict]:
    return [{"code": code, "name_en": en, "name_ar": ar,
             "model_status": "configured" if getattr(get_settings(), ADAPTERS[code].setting) else "not_connected"}
            for code, (en, ar) in LANGUAGES.items()]
