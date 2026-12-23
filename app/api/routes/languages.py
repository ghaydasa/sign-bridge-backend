from fastapi import APIRouter

from app.schemas.common import ok
from app.services.language_manager import list_languages

router = APIRouter()


@router.get("/languages")
def languages():
    return ok(list_languages())
