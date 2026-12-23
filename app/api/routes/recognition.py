from fastapi import APIRouter, File, Form, UploadFile

from app.schemas.common import Lang, ok
from app.services.recognition import ADAPTERS
from app.utils.uploads import LANDMARKS, VIDEO, temp_upload

router = APIRouter()


@router.post("/recognition/predict")
def predict(language: Lang = Form(), consent: bool = Form(False), file: UploadFile = File()):
    with temp_upload(file, VIDEO | LANDMARKS, consent) as path:
        result = ADAPTERS[language.value].recognize(path)
    return ok(result, "demo" if result["is_demo"] else "ok")
