"""American Sign Language adapter."""
from .base import LanguageAdapter


class ASLAdapter(LanguageAdapter):
    code, setting = "ASL", "asl_model"
    demo_glosses = ("ME", "NEED", "DOCTOR")
