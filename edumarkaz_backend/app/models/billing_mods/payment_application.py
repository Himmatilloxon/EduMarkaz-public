import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import Float, DateTime, ForeignKey, String, Enum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import PaymentStatus, SubscriptionPlan

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumarkaz_backend.app.models.course_enrollment import CourseEnrollment


class PaymentApplication(Base):
    __tablename__ = "payment_applications"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)

    applicant_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False
    )

    plan: Mapped[SubscriptionPlan] = mapped_column(Enum(SubscriptionPlan), nullable=False)
    amount_paid: Mapped[float] = mapped_column(Float, nullable=False)
    paid_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), nullable=False)

    path: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus), nullable=False, default=PaymentStatus.pending
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    applicant: Mapped["User"] = relationship("backend.models.auth.users.User", backref="payment_applications", lazy="raise")
    enrollments: Mapped[List["CourseEnrollment"]] = relationship(
        "backend.models.edumarkaz.course_enrollment.CourseEnrollment", back_populates="payment", lazy="raise"
    )
