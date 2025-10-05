import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import DateTime, ForeignKey, Boolean, Enum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import SubscriptionPlan

if TYPE_CHECKING:
    from edumarkaz_backend.app.models.education_center import EducationCenter
    from edumarkaz_backend.app.models.billing_mods.subscription_payment import SubscriptionPayment
    from edumarkaz_backend.app.models.billing_mods.commission import CommissionPayment


class Subscription(Base):
    __tablename__ = "subscriptions"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    center_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("edumarkaz.education_centers.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    plan: Mapped[SubscriptionPlan] = mapped_column(Enum(SubscriptionPlan), nullable=False)

    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    end_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)  # for auto-renewing

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True)
    is_trial: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(),
                                                 onupdate=func.now())

    center: Mapped["EducationCenter"] = relationship("backend.models.edumarkaz.education_center.EducationCenter", back_populates="subscriptions", lazy="raise")
    payments: Mapped[List["SubscriptionPayment"]] = relationship(
        "backend.models.edumarkaz.billing_mods.subscription_payment.SubscriptionPayment",
        back_populates="subscription",
        cascade="all, delete-orphan",
        lazy = "raise"
    )
