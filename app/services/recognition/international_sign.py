"""International Sign adapter."""
from .base import LanguageAdapter


class ISAdapter(LanguageAdapter):
    code, setting = "IS", "is_model"
    demo_glosses = ("ME", "WANT", "WATER")
