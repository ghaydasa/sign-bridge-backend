from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import tables as t
from app.repositories import data as repo
from app.schemas.common import Lang, ok

router = APIRouter()


@router.get("/lessons")
def index(language: Lang | None = None,
          level: Literal["beginner", "intermediate", "advanced"] | None = None,
          db: Session = Depends(get_db)):
    return ok([repo.row(x) for x in repo.lessons(db, language.value if language else None, level)])


@router.get("/lessons/{lesson_id}")
def detail(lesson_id: int, db: Session = Depends(get_db)):
    return ok(repo.row(repo.get(db, t.Lesson, lesson_id)))
