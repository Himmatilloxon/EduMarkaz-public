import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import DateTime, ForeignKey, Text, String, func, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from edumanage_backend.app.models.associations import student_center_association
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumanage_backend.app.models.education_center import EducationCenter
    from edumanage_backend.app.models.group import Group
    from edumanage_backend.app.models.task_submission import TaskSubmission
    from edumanage_backend.app.models.student_attendance import StudentAttendance


class Student(Base):
    __tablename__ = "students"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    surname: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    longitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    is_local: Mapped[bool] = mapped_column(Boolean, default=True)

    profile_image: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship(
        "backend.models.auth.users.User",
        back_populates="edumanage_students",
        uselist=False, lazy="raise")

    education_centers: Mapped[List["EducationCenter"]] = relationship(
        "backend.models.edumanage.education_center.EducationCenter",
        secondary=student_center_association,
        back_populates="students",
        lazy="raise"
    )

    groups: Mapped[List["Group"]] = relationship(
        "backend.models.edumanage.group.Group",
        secondary="edumanage.group_student_association",
        back_populates="students",
        lazy="raise"
    )

    submissions: Mapped[List["TaskSubmission"]] = relationship(
        "backend.models.edumanage.task_submission.TaskSubmission",
        back_populates="student",
        cascade="all, delete-orphan", lazy="raise"
    )

    student_attendance: Mapped[List["StudentAttendance"]] = relationship(
        "backend.models.edumanage.student_attendance.StudentAttendance",
        back_populates="student",
    )
