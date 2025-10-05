import uuid
from datetime import datetime
from typing import List, TYPE_CHECKING

from sqlalchemy import String, Text, Float, DateTime, Enum, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import UzbRegions, CenterBillingMode
from edumarkaz_backend.app.models.associations import teacher_center_association, student_center_association

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumarkaz_backend.app.models.student import Student
    from edumarkaz_backend.app.models.teacher import Teacher
    from edumarkaz_backend.app.models.billing_mods.subscription import Subscription
    from edumarkaz_backend.app.models.billing_mods.commission import CommissionPayment


class EducationCenter(Base):
    __tablename__ = "education_centers"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), primary_key=True, default=uuid.uuid4)
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    latitude: Mapped[str | None] = mapped_column(String, nullable=True)
    longitude: Mapped[str | None] = mapped_column(String, nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    instagram: Mapped[str | None] = mapped_column(String(255), nullable=True)
    telegram: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rating: Mapped[float] = mapped_column(Float, default=0.0)
    score: Mapped[float] = mapped_column(Float, default=0.0)
    region: Mapped[UzbRegions] = mapped_column(Enum(UzbRegions), default=UzbRegions.unknown)
    billing_mode: Mapped[CenterBillingMode] = mapped_column(Enum(CenterBillingMode), default=CenterBillingMode.commission)

    profile_image: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship(
        "backend.models.auth.users.User",
        back_populates="education_centers",
        uselist=False, lazy="raise"

    )

    students: Mapped[List["Student"]] = relationship(
        "backend.models.edumarkaz.student.Student",
        secondary=student_center_association,
        back_populates="education_centers",
        lazy="raise"
    )

    teachers: Mapped[List["Teacher"]] = relationship(
        "backend.models.edumarkaz.teacher.Teacher",
        secondary=teacher_center_association,
        back_populates="education_centers",
        lazy="raise"
    )

    subscriptions: Mapped[List["Subscription"]] = relationship(
        "backend.models.edumarkaz.billing_mods.subscription.Subscription",
        back_populates="center",
        cascade="all, delete-orphan",
        lazy="raise"
    )

    commission_payments: Mapped[List["CommissionPayment"]] = relationship(
        "backend.models.edumarkaz.billing_mods.commission.CommissionPayment",
        back_populates="center",
        cascade="all, delete-orphan",
        lazy="raise"
    )
