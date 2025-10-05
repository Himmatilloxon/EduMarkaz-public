import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumarkaz_backend.app.models.chat_models.message import Message


class Chat(Base):
    __tablename__ = "chats"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    user1_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        nullable=False
    )
    user2_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user1: Mapped["User"] = relationship(
        "backend.models.auth.users.User",
        foreign_keys=[user1_id],
        back_populates="chats_user1",
        passive_deletes=True,
        lazy="raise"
    )
    user2: Mapped["User"] = relationship(
        "backend.models.auth.users.User",
        foreign_keys=[user2_id],
        back_populates="chats_user2",
        passive_deletes=True,
        lazy="raise"
    )

    messages: Mapped[List["Message"]] = relationship(
        "backend.models.edumarkaz.chat_models.message.Message",
        back_populates="chat",
        cascade="all, delete-orphan",
        lazy="raise"
    )
