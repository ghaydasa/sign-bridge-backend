"""Request schemas and the response envelope."""
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, Field

from app.core.config import get_settings


class Lang(str, Enum):
    SSL = "SSL"
    ASL = "ASL"
    IS = "IS"


class Token(BaseModel):
    gloss: str = Field(min_length=1, max_length=64)
    confidence: float = Field(ge=0, le=1)
    order: int = Field(ge=0)
    timestamp: float | None = None


class TranslationIn(BaseModel):
    language: Lang
    tokens: list[Token] = Field(min_length=1, max_length=100)
    context: list[str] = Field(default_factory=list, max_length=20)
    is_demo: bool = False


class SynthesizeIn(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


class ProgressIn(BaseModel):
    kind: Literal["lesson_completed", "favorite_sign"]
    item_id: int


class ConversationIn(BaseModel):
    language: Lang


class MessageIn(BaseModel):
    sender: Literal["signer", "speaker"]
    text: str = Field(min_length=1, max_length=2000)
    source: Literal["typed", "sign", "speech"] = "typed"
    is_demo: bool = False


def ok(data: Any, status: str = "ok", **extra: Any) -> dict:
    return {"success": True, "status": status, "mode": get_settings().app_mode,
            "data": data, "error": None, **extra}
