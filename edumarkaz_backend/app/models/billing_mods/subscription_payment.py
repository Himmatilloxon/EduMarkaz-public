import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Float, DateTime, ForeignKey, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import PaymentStatus

if TYPE_CHECKING:
    from edumarkaz_backend.app.models.billing_mods.subscription import Subscription


class SubscriptionPayment(Base):
    __tablename__ = "subscription_payments"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    subscription_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("edumarkaz.subscriptions.id", ondelete="CASCADE"),
        nullable=False
    )

    amount: Mapped[float] = mapped_column(Float, nullable=False)
    paid_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus),
        default=PaymentStatus.success
    )
    provider: Mapped[str] = mapped_column(String)
    transaction_id: Mapped[str] = mapped_column(String)

    subscription: Mapped["Subscription"] = relationship(
        "backend.models.edumarkaz.billing_mods.subscription.Subscription",
        back_populates="payments",
        lazy="raise"
    )
