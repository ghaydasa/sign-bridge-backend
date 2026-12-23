from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.database import get_db
from app.models import tables as t
from app.repositories import data as repo
from app.schemas.common import Lang, ProgressIn, ok
from app.services.learning_engine import recommend

router = APIRouter()


def summary(db: Session, user: str, language: str) -> dict:
    saved = repo.progress(db, user)
    done = [p.item_id for p in saved if p.kind == "lesson_completed"]
    return {
        "completed_lessons": done,
        "favorite_signs": [p.item_id for p in saved if p.kind == "favorite_sign"],
        "achievements": [name for name, need in (("first_lesson", 1), ("five_lessons", 5)) if len(done) >= need],
        "practice_history": [repo.row(a) for a in repo.attempts(db, user)],
        "recommended_next": recommend(db, user, language),
    }


@router.get("/progress")
def read(language: Lang = Lang.SSL, user: str = Depends(current_user), db: Session = Depends(get_db)):
    return ok(summary(db, user, language.value))


@router.post("/progress")
def save(body: ProgressIn, user: str = Depends(current_user), db: Session = Depends(get_db)):
    model = t.Lesson if body.kind == "lesson_completed" else t.Sign
    item = repo.get(db, model, body.item_id)
    if not any(p.kind == body.kind and p.item_id == body.item_id for p in repo.progress(db, user)):
        repo.add(db, t.Progress(user_id=user, kind=body.kind, item_id=body.item_id))
    return ok(summary(db, user, item.language))
