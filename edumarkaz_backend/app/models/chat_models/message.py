import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Text, DateTime, Boolean, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base

if TYPE_CHECKING:
    from edumarkaz_backend.app.models.chat_models.chat import Chat
    from shared.app.models.auth.users import User


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    chat_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edumarkaz.chats.id", ondelete="CASCADE"),
        nullable=False
    )
    sender_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        nullable=False
    )
    recipient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        nullable=False
    )

    text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)

    chat: Mapped["Chat"] = relationship("backend.models.edumarkaz.chat_models.chat.Chat", back_populates="messages", lazy="raise")
    sender: Mapped["User"] = relationship(
        "backend.models.auth.users.User",
        foreign_keys=[sender_id],
        back_populates="sent_messages",
        passive_deletes=True,
        lazy="raise"
    )
    recipient: Mapped["User"] = relationship(
        "backend.models.auth.users.User",
        foreign_keys=[recipient_id],
        back_populates="received_messages",
        passive_deletes=True,
        lazy="raise"
    )
