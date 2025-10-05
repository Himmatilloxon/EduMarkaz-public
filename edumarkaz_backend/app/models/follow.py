import uuid
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, CheckConstraint, func
from sqlalchemy.dialects.postgresql import UUID

from shared.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shared.app.models.auth.users import User


class Follow(Base):
    __tablename__ = "follows"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    follower_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    followed_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    follower: Mapped["User"] = relationship("backend.models.auth.users.User", foreign_keys=[follower_id], back_populates="following", lazy="raise")
    followed: Mapped["User"] = relationship("backend.models.auth.users.User", foreign_keys=[followed_id], back_populates="followers", lazy="raise")

    __table_args__ = (
        UniqueConstraint("follower_id", "followed_id", name="unique_follow"),
        CheckConstraint("follower_id != followed_id", name="no_self_follow"),
        {"schema": "edumarkaz"}
    )
