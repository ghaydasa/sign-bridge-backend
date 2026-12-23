"""Smart Context AI, first version: transparent rules over an ordered sequence.

This is NOT a trained language model. To upgrade, implement `ContextTranslator`
and assign it to `translator`. Each language has its own lexicon and grammar slot.
"""
from typing import Protocol

from app.core.config import get_settings
from app.schemas.common import TranslationIn

# Starter lexicons, kept separate per language. Validate with Deaf signers.
BASE = {"ME": "أنا", "NEED": "أحتاج", "WANT": "أريد", "HELP": "مساعدة", "DOCTOR": "طبيب",
        "WATER": "ماء", "HOSPITAL": "مستشفى", "YOU": "أنت", "WHERE": "أين", "THANKS": "شكرًا"}
LEXICONS = {"SSL": dict(BASE), "ASL": dict(BASE), "IS": dict(BASE)}
TEMPLATES = {
    ("ME", "NEED", "HELP"): "أحتاج إلى مساعدة.",
    ("ME", "NEED", "DOCTOR"): "أحتاج إلى طبيب.",
    ("ME", "WANT", "WATER"): "أريد ماءً.",
    ("WHERE", "HOSPITAL"): "أين المستشفى؟",
    ("HOSPITAL", "WHERE"): "أين المستشفى؟",
}
RULES = {lang: dict(TEMPLATES) for lang in LEXICONS}


class ContextTranslator(Protocol):
    def translate(self, request: TranslationIn) -> dict: ...


class RuleTranslator:
    def translate(self, request: TranslationIn) -> dict:
        lang = request.language.value
        threshold = get_settings().confidence_threshold
        tokens = sorted(request.tokens, key=lambda t: t.order)
        glosses = tuple(t.gloss.upper() for t in tokens)
        uncertain = [{"gloss": t.gloss, "order": t.order,
                      "reason": "low_confidence" if t.confidence < threshold else "unknown_sign"}
                     for t in tokens
                     if t.confidence < threshold or t.gloss.upper() not in LEXICONS[lang]]
        sentence, method = None, "none"
        if not uncertain:
            if glosses in RULES[lang]:
                sentence, method = RULES[lang][glosses], "context_rule"
            else:
                sentence, method = " ".join(LEXICONS[lang][g] for g in glosses), "word_by_word_fallback"
        return {
            "language": lang,
            "translation_ar": sentence,
            "sequence": list(glosses),
            # Weakest token: one bad sign can change the whole meaning.
            "confidence": min(t.confidence for t in tokens),
            "uncertain_tokens": uncertain,
            "method": method,
            "processing_status": "needs_review" if uncertain else
                                 ("completed" if method == "context_rule" else "partial"),
            "is_demo": request.is_demo,
        }


translator: ContextTranslator = RuleTranslator()
