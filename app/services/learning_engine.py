"""Practice evaluation and lesson recommendations. Never invents scores."""
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import tables as t
from app.repositories import data as repo
from app.services.recognition import ADAPTERS


def recommend(db: Session, user_id: str, language: str) -> dict | None:
    """First uncompleted lesson, ordered from beginner to advanced."""
    done = {p.item_id for p in repo.progress(db, user_id) if p.kind == "lesson_completed"}
    rank = {"beginner": 0, "intermediate": 1, "advanced": 2}
    for lesson in sorted(repo.lessons(db, language), key=lambda x: (rank[x.level], x.order)):
        if lesson.id not in done:
            return {"lesson_id": lesson.id, "title_ar": lesson.title_ar, "level": lesson.level}
    return None


def evaluate(db: Session, user_id: str, sign: t.Sign, media: Path) -> dict:
    result = {"status": "demo", "score": None, "feedback": "وضع تجريبي: لم يتم تقييم محاولتك.",
              "improve": [], "model_status": "not_connected"}
    if get_settings().app_mode == "production":
        model = ADAPTERS[sign.language].model
        reference = Path(sign.reference_path) if sign.reference_path else None
        if model is None or not hasattr(model, "evaluate"):
            result.update(status="model_unavailable", feedback="لا يوجد نموذج تقييم متصل.")
        elif not (sign.validated and reference and reference.is_file()):
            result.update(status="reference_unavailable", feedback="لا يوجد مرجع معتمد لهذه الإشارة.",
                          model_status="connected")
        else:
            out = model.evaluate(media, sign.gloss, reference)
            result = {"status": "evaluated", "score": out["score"], "feedback": out["feedback"],
                      "improve": out["improve"], "model_status": "connected"}
    repo.add(db, t.PracticeAttempt(user_id=user_id, language=sign.language, sign_id=sign.id,
                                   status=result["status"], score=result["score"]))
    result["recommended_next"] = recommend(db, user_id, sign.language)
    return result
