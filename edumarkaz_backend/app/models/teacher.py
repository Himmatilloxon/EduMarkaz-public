import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import DateTime, CheckConstraint, Text, String, Float, Enum, Integer, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.enums import CourseCategoryType
from edumarkaz_backend.app.models.associations import teacher_center_association, course_teacher_association
from shared.database import Base
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumarkaz_backend.app.models.education_center import EducationCenter
    from edumarkaz_backend.app.models.course import Course


class Teacher(Base):
    __tablename__ = "teachers"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    surname: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    specialization: Mapped[CourseCategoryType] = mapped_column(
        Enum(CourseCategoryType),
        default=CourseCategoryType.undefined
    )
    experience: Mapped[Optional[int]] = mapped_column(
        Integer,
        CheckConstraint("experience >= 0"),
        default=0,
        nullable=True
    )
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    average_rating: Mapped[float] = mapped_column(Float, default=0.0)
    latitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    longitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    profile_image: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="teachers", uselist=False)
    education_centers: Mapped[List["EducationCenter"]] = relationship(
        "backend.models.edumarkaz.education_center.EducationCenter",
        secondary=teacher_center_association,
        back_populates="teachers",
        lazy="raise"
    )
    courses: Mapped[List["Course"]] = relationship(
        "backend.models.edumarkaz.course.Course",
        secondary=course_teacher_association,
        back_populates="teachers",
        lazy="raise"
    )
