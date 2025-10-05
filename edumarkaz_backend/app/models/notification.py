import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Boolean, String, JSON, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import NotificationType, NotificationAudience
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shared.app.models.auth.users import User


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    recipient_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    sender_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="SET NULL"), nullable=True)

    notification_type: Mapped[NotificationType] = mapped_column(Enum(NotificationType, name="notificationtype"), nullable=False)
    data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    message: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    audience: Mapped[Optional[NotificationAudience]] = mapped_column(Enum(NotificationAudience, name="notificationaudience"), nullable=True)

    recipient: Mapped["User"] = relationship(
        "backend.models.auth.users.User",
        foreign_keys=[recipient_id],
        back_populates="received_notifications",
        passive_deletes=True,
        lazy="raise"
    )

    sender: Mapped[Optional["User"]] = relationship(
        "backend.models.auth.users.User",
        foreign_keys=[sender_id],
        back_populates="sent_notifications",
        passive_deletes=True,
        lazy="raise"
    )
