import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base

if TYPE_CHECKING:
    from edumarkaz_backend.app.models.education_center import EducationCenter

class CommissionPayment(Base):
    __tablename__ = "commission_payments"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    center_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("edumarkaz.education_centers.id", ondelete="CASCADE")
    )

    amount: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    center: Mapped["EducationCenter"] = relationship(
        "backend.models.edumarkaz.education_center.EducationCenter", back_populates="commission_payments", lazy="raise"
    )
