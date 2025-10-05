import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Text, Date, DateTime, ForeignKey, func, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import AchievementStatus, IssuerType

if TYPE_CHECKING:
    from shared.app.models.auth.users import User

class Achievement(Base):
    __tablename__ = "achievements"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    date_awarded: Mapped[date | None] = mapped_column(Date, nullable=True)
    issuer_type: Mapped[IssuerType] = mapped_column(
        Enum(IssuerType, name="issuertype", create_type=True), default=IssuerType.undefined
    )
    evidence_id: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[AchievementStatus] = mapped_column(
        Enum(AchievementStatus, name="achievementstatus", create_type=True),
        default=AchievementStatus.unverified
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="achievements", foreign_keys=[user_id], lazy="raise")
