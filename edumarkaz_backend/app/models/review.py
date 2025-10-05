import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Integer, Text, DateTime, Enum, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import ReviewTargetType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shared.app.models.auth.users import User


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reviewed_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    reviewed_type: Mapped[ReviewTargetType] = mapped_column(Enum(ReviewTargetType, name="reviewtargettype"), nullable=False)

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="reviews", passive_deletes=True, lazy="raise")
