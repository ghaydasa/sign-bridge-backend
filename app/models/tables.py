"""Database tables."""
from datetime import datetime, timezone

from sqlalchemy import JSON, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(default=now)


class Language(Base):
    __tablename__ = "languages"
    code: Mapped[str] = mapped_column(String(3), primary_key=True)
    name_en: Mapped[str]
    name_ar: Mapped[str]


class Sign(Base):
    __tablename__ = "signs"
    __table_args__ = (UniqueConstraint("language", "gloss", "variant"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    language: Mapped[str] = mapped_column(ForeignKey("languages.code"), index=True)
    gloss: Mapped[str] = mapped_column(index=True)
    word_ar: Mapped[str]
    variant: Mapped[str] = mapped_column(default="default")
    description: Mapped[str] = mapped_column(Text, default="")
    keywords: Mapped[str] = mapped_column(default="")
    notes: Mapped[str] = mapped_column(default="")
    media_url: Mapped[str | None]
    reference_path: Mapped[str | None]
    validated: Mapped[bool] = mapped_column(default=False)
    is_demo: Mapped[bool] = mapped_column(default=False)


class Lesson(Base):
    __tablename__ = "lessons"
    id: Mapped[int] = mapped_column(primary_key=True)
    language: Mapped[str] = mapped_column(ForeignKey("languages.code"), index=True)
    level: Mapped[str]  # beginner | intermediate | advanced
    order: Mapped[int]
    title_ar: Mapped[str]
    objectives: Mapped[list] = mapped_column(JSON, default=list)
    content: Mapped[str] = mapped_column(Text, default="")
    sign_ids: Mapped[list] = mapped_column(JSON, default=list)
    is_demo: Mapped[bool] = mapped_column(default=False)


class PracticeAttempt(Base):
    __tablename__ = "practice_attempts"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    language: Mapped[str]
    sign_id: Mapped[int] = mapped_column(ForeignKey("signs.id"))
    status: Mapped[str]
    score: Mapped[float | None]
    created_at: Mapped[datetime] = mapped_column(default=now)


class Progress(Base):
    __tablename__ = "progress"
    __table_args__ = (UniqueConstraint("user_id", "kind", "item_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str]  # lesson_completed | favorite_sign
    item_id: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=now)


class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    language: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=now)


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), index=True)
    sender: Mapped[str]  # signer | speaker
    text: Mapped[str] = mapped_column(Text)
    source: Mapped[str]  # typed | sign | speech
    is_demo: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=now)


class EmergencyPhrase(Base):
    __tablename__ = "emergency_phrases"
    id: Mapped[int] = mapped_column(primary_key=True)
    language: Mapped[str] = mapped_column(ForeignKey("languages.code"), index=True)
    text_ar: Mapped[str]
    media_url: Mapped[str | None]
    validated: Mapped[bool] = mapped_column(default=False)
