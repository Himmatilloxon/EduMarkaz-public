import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    DateTime, Float, Integer, Enum, ForeignKey, Index, String, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import AdStatus, AdSource, SponsoredTargetType, SponsoredTagType
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from shared.app.models.auth.users import User


class Sponsored(Base):
    __tablename__ = "sponsored"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    target_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), nullable=True)
    target_type: Mapped[Optional[SponsoredTargetType]] = mapped_column(
        Enum(SponsoredTargetType, name="sponsoredtargettype"), nullable=True
    )

    amount_paid: Mapped[float] = mapped_column(Float, nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=func.now())
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    status: Mapped[AdStatus] = mapped_column(Enum(AdStatus, name="adstatus"), default=AdStatus.active)
    source: Mapped[AdSource] = mapped_column(Enum(AdSource, name="adsource"), default=AdSource.external)
    tag_type: Mapped[SponsoredTagType] = mapped_column(Enum(SponsoredTagType, name="sponsoredtagtype"), default=SponsoredTagType.new)

    clicks: Mapped[int] = mapped_column(Integer, default=0)
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    view_count: Mapped[int] = mapped_column(Integer, default=0)

    priority_score: Mapped[float] = mapped_column(Float, default=0.0)

    created_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="SET NULL"), nullable=True
    )
    created_by: Mapped[Optional["User"]] = relationship("backend.models.auth.users.User", passive_deletes=True, lazy="raise")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    __table_args__ = (
        Index("ix_sponsored_ads_target", "target_id", "target_type"),
        {"schema": "edumarkaz"}
    )
