"""Database queries."""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import tables as t
from app.utils.errors import not_found


def row(obj) -> dict:
    """Public dictionary of a row (server file paths are never exposed)."""
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns if c.name != "reference_path"}


def add(db: Session, obj):
    db.add(obj)
    db.commit()
    return obj


def get(db: Session, model, key):
    obj = db.get(model, key)
    if obj is None:
        raise not_found(model.__name__)
    return obj


def ensure_user(db: Session, user_id: str) -> None:
    if db.get(t.User, user_id) is None:
        add(db, t.User(id=user_id))


def signs(db: Session, language: str | None, q: str | None, limit: int) -> list[t.Sign]:
    query = select(t.Sign).order_by(t.Sign.id).limit(limit)
    if language:
        query = query.where(t.Sign.language == language)
    if q:
        query = query.where(or_(*(c.icontains(q, autoescape=True)
                                  for c in (t.Sign.gloss, t.Sign.word_ar, t.Sign.keywords))))
    return list(db.scalars(query))


def lessons(db: Session, language: str | None = None, level: str | None = None) -> list[t.Lesson]:
    query = select(t.Lesson).order_by(t.Lesson.order)
    if language:
        query = query.where(t.Lesson.language == language)
    if level:
        query = query.where(t.Lesson.level == level)
    return list(db.scalars(query))


def progress(db: Session, user_id: str) -> list[t.Progress]:
    return list(db.scalars(select(t.Progress).where(t.Progress.user_id == user_id)))


def attempts(db: Session, user_id: str) -> list[t.PracticeAttempt]:
    return list(db.scalars(select(t.PracticeAttempt).where(t.PracticeAttempt.user_id == user_id)
                           .order_by(t.PracticeAttempt.id.desc()).limit(50)))


def messages(db: Session, conversation_id: int) -> list[t.Message]:
    return list(db.scalars(select(t.Message).where(t.Message.conversation_id == conversation_id)
                           .order_by(t.Message.id)))


def emergency(db: Session, language: str | None) -> list[t.EmergencyPhrase]:
    query = select(t.EmergencyPhrase).order_by(t.EmergencyPhrase.id)
    if language:
        query = query.where(t.EmergencyPhrase.language == language)
    return list(db.scalars(query))
