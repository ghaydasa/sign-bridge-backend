from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.common import TranslationIn, ok
from app.services import context_engine
from app.utils.errors import AppError

router = APIRouter()


@router.post("/translation")
def translate(body: TranslationIn):
    if body.is_demo and get_settings().app_mode == "production":
        raise AppError(422, "demo_data_rejected", "Demo tokens are not accepted in production")
    result = context_engine.translator.translate(body)
    return ok(result, result["processing_status"])
