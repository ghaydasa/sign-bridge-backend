from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.database import get_db
from app.models import tables as t
from app.repositories import data as repo
from app.schemas.common import Lang, ok
from app.services import learning_engine
from app.utils.errors import AppError
from app.utils.uploads import LANDMARKS, VIDEO, temp_upload

router = APIRouter()


@router.post("/practice/evaluate")
def evaluate(language: Lang = Form(), sign_id: int = Form(), consent: bool = Form(False),
             file: UploadFile = File(), user: str = Depends(current_user), db: Session = Depends(get_db)):
    sign = repo.get(db, t.Sign, sign_id)
    if sign.language != language.value:
        raise AppError(422, "language_mismatch", "This sign belongs to a different language")
    with temp_upload(file, VIDEO | LANDMARKS, consent) as path:
        result = learning_engine.evaluate(db, user, sign, path)
    return ok(result, result["status"])
