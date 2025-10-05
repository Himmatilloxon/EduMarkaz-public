import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Index, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import SavedTargetType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shared.app.models.auth.users import User


class Saved(Base):
    __tablename__ = "saved"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    target_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    target_type: Mapped[SavedTargetType] = mapped_column(Enum(SavedTargetType, name="savedtargettype"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="saved", passive_deletes=True, lazy="raise")

    __table_args__ = (
        Index("ix_saved_target", "target_id", "target_type"),
        UniqueConstraint("user_id", "target_id", "target_type", name="uix_user_save_once"),
        {"schema": "edumarkaz"}
    )
