"""Common interface for recognition models and language adapters.

A real model is any class with `predict` and (optionally) `evaluate`.
It receives a video or landmark file, so it can use movement over time,
face and body, not only static hand shapes.
"""
import importlib
from pathlib import Path
from typing import Protocol

from app.core.config import get_settings
from app.schemas.common import Token
from app.utils.errors import AppError


class RecognitionModel(Protocol):
    def predict(self, media: Path) -> list[Token]: ...
    # Optional: def evaluate(self, media: Path, gloss: str, reference: Path)
    #     -> {"score": float 0..1, "feedback": str, "improve": list[str]}


class LanguageAdapter:
    code: str
    setting: str
    demo_glosses: tuple[str, ...]

    def __init__(self) -> None:
        self._model: RecognitionModel | None = None
        self._loaded_from = ""

    @property
    def model(self) -> RecognitionModel | None:
        target = getattr(get_settings(), self.setting)
        if target != self._loaded_from:
            self._model, self._loaded_from = None, ""
            if target:
                try:
                    module, name = target.split(":")
                    self._model = getattr(importlib.import_module(module), name)()
                except Exception as exc:
                    raise AppError(503, "model_load_failed", f"Could not load the {self.code} model") from exc
                self._loaded_from = target
        return self._model

    def recognize(self, media: Path) -> dict:
        if get_settings().app_mode == "demo":
            tokens = [Token(gloss=g, confidence=c, order=i)
                      for i, (g, c) in enumerate(zip(self.demo_glosses, (0.95, 0.9, 0.45)))]
            return {"language": self.code, "tokens": tokens, "is_demo": True,
                    "model_status": "not_connected",
                    "notice": "Sample data. The uploaded file was not analysed."}
        if self.model is None:
            raise AppError(503, "model_unavailable", f"No recognition model is connected for {self.code}")
        return {"language": self.code, "tokens": self.model.predict(media), "is_demo": False,
                "model_status": "connected", "notice": None}
