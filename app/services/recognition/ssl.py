"""Saudi Sign Language adapter."""
from .base import LanguageAdapter


class SSLAdapter(LanguageAdapter):
    code, setting = "SSL", "ssl_model"
    demo_glosses = ("ME", "NEED", "HELP")
