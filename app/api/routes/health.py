from fastapi import APIRouter

from app.schemas.common import ok

router = APIRouter()


@router.get("/health")
def health():
    return ok({"service": "sign-bridge"})
