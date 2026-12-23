from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import tables as t
from app.repositories import data as repo
from app.schemas.common import ConversationIn, MessageIn, ok
from app.utils.errors import AppError, not_found

router = APIRouter()


def owned(db: Session, conversation_id: int, user: str) -> t.Conversation:
    conversation = repo.get(db, t.Conversation, conversation_id)
    if conversation.user_id != user:
        raise not_found("Conversation")
    return conversation


@router.post("/conversations", status_code=201)
def create(body: ConversationIn, user: str = Depends(current_user), db: Session = Depends(get_db)):
    return ok(repo.row(repo.add(db, t.Conversation(user_id=user, language=body.language.value))))


@router.get("/conversations/{conversation_id}")
def read(conversation_id: int, user: str = Depends(current_user), db: Session = Depends(get_db)):
    conversation = owned(db, conversation_id, user)
    return ok(repo.row(conversation) | {"messages": [repo.row(m) for m in repo.messages(db, conversation_id)]})


@router.post("/conversations/{conversation_id}/messages", status_code=201)
def send(conversation_id: int, body: MessageIn, user: str = Depends(current_user), db: Session = Depends(get_db)):
    owned(db, conversation_id, user)
    if body.is_demo and get_settings().app_mode == "production":
        raise AppError(422, "demo_data_rejected", "Demo messages are not accepted in production")
    return ok(repo.row(repo.add(db, t.Message(conversation_id=conversation_id, **body.model_dump()))))
