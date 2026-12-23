from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import tables as t
from app.repositories import data as repo
from app.schemas.common import Lang, ok

router = APIRouter()


@router.get("/dictionary")
def search(language: Lang | None = None, q: str | None = Query(None, max_length=64),
           limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    found = repo.signs(db, language.value if language else None, q, limit)
    return ok([repo.row(s) for s in found])


@router.get("/dictionary/{sign_id}")
def detail(sign_id: int, db: Session = Depends(get_db)):
    return ok(repo.row(repo.get(db, t.Sign, sign_id)))
