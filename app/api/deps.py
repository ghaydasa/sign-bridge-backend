"""Shared dependencies. Replace `current_user` with real token verification."""
import re

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories import data as repo
from app.utils.errors import AppError


def current_user(x_user_id: str = Header(), db: Session = Depends(get_db)) -> str:
    """NOT authentication: trusts the header. Fine for local development only."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", x_user_id):
        raise AppError(422, "invalid_user_id", "X-User-Id must be 1-64 letters, digits, - or _")
    repo.ensure_user(db, x_user_id)
    return x_user_id
