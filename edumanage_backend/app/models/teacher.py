import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import DateTime, CheckConstraint, Text, String, Enum, Integer, func, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.enums import CourseCategoryType
from shared.database import Base

from edumanage_backend.app.models.associations import teacher_center_association
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumanage_backend.app.models.education_center import EducationCenter
    from edumanage_backend.app.models.course import Course
    from edumanage_backend.app.models.task import Task
    from edumanage_backend.app.models.session import Session
    from edumanage_backend.app.models.schedule import Schedule
    from edumanage_backend.app.models.teacher_attendance import TeacherAttendance

class Teacher(Base):
    __tablename__ = "teachers"
    __table_args__ = {"schema": "edumanage"}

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
    latitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    longitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    is_local: Mapped[bool] = mapped_column(Boolean, default=True)

    profile_image: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="edumanage_teachers", uselist=False, lazy="raise")
    education_centers: Mapped[List["EducationCenter"]] = relationship(
        "backend.models.edumanage.education_center.EducationCenter",
        secondary=teacher_center_association,
        back_populates="teachers",
        lazy="raise"
    )
    courses: Mapped[List["Course"]] = relationship("backend.models.edumanage.course.Course", back_populates="teacher", cascade="all, delete-orphan", lazy="raise")

    tasks: Mapped[List["Task"]] = relationship(
        "backend.models.edumanage.task.Task",
        back_populates="teacher",
        cascade="all, delete-orphan", lazy="raise")

    sessions: Mapped[List["Session"]] = relationship("backend.models.edumanage.session.Session", back_populates="teacher", cascade="all, delete-orphan", lazy="raise")
    schedules: Mapped[List["Schedule"]] = relationship("backend.models.edumanage.schedule.Schedule", back_populates="teacher", lazy="raise",
                              cascade="all, delete-orphan")

    teacher_attendance: Mapped[List["TeacherAttendance"]] = relationship(
        "backend.models.edumanage.teacher_attendance.TeacherAttendance",
        back_populates="teacher",
    )
