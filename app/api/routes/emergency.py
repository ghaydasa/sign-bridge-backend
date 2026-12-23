from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories import data as repo
from app.schemas.common import Lang, ok

router = APIRouter()


@router.get("/emergency/phrases")
def phrases(language: Lang | None = None, db: Session = Depends(get_db)):
    found = repo.emergency(db, language.value if language else None)
    return ok([repo.row(p) | {"sign_media_status": "available" if p.validated and p.media_url else "not_available"}
               for p in found])
