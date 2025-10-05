import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, func, Enum, String, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import EnrollmentStatus

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumarkaz_backend.app.models.course import Course
    from edumarkaz_backend.app.models.billing_mods.payment_application import PaymentApplication


class CourseEnrollment(Base):
    __tablename__ = "course_enrollments"
    __table_args__ = (
        UniqueConstraint("user_id", "course_id", name="unique_user_course"),
        {"schema": "edumarkaz"}
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id"), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("edumarkaz.courses.id"), nullable=False)

    applied_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    price: Mapped[float] = mapped_column(Float, nullable=False)
    discount: Mapped[float] = mapped_column(Float, default=0.0)
    duration: Mapped[str | None] = mapped_column(String, nullable=True)

    status: Mapped[EnrollmentStatus] = mapped_column(Enum(EnrollmentStatus), default=EnrollmentStatus.pending)
    payment_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("edumarkaz.payment_applications.id"), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="enrollments", lazy="raise")
    course: Mapped["Course"] = relationship("backend.models.edumarkaz.course.Course", back_populates="enrollments", lazy="raise")
    payment: Mapped["PaymentApplication"] = relationship("backend.models.edumarkaz.billing_mods.payment_application.PaymentApplication", back_populates="enrollments", lazy="raise")
