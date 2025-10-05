import uuid
from datetime import datetime, date, time
from typing import TYPE_CHECKING, List

from sqlalchemy import ForeignKey, Enum, DateTime, Time, Date, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import SessionStatus


if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumanage_backend.app.models.group import Group
    from edumanage_backend.app.models.teacher import Teacher
    from edumanage_backend.app.models.course import Course
    from edumanage_backend.app.models.schedule import Schedule
    from edumanage_backend.app.models.student_attendance import StudentAttendance
    from edumanage_backend.app.models.teacher_attendance import TeacherAttendance
    from edumanage_backend.app.models.task import Task


class Session(Base):
    __tablename__ = "sessions"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    schedule_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edumanage.schedules.id", ondelete="SET NULL"),
        nullable=True
    )

    group_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edumanage.groups.id", ondelete="CASCADE"),
        nullable=False
    )

    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edumanage.teachers.id", ondelete="CASCADE"),
        nullable=False
    )

    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edumanage.courses.id", ondelete="CASCADE"),
        nullable=False
    )

    # Specific date instead of weekday
    date: Mapped[date] = mapped_column(Date, nullable=False)

    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)

    status: Mapped[SessionStatus] = mapped_column(
        Enum(SessionStatus, name="sessionstatus"),
        default=SessionStatus.planned,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    schedule: Mapped["Schedule"] = relationship(
        "backend.models.edumanage.schedule.Schedule",
        back_populates="sessions", lazy="raise")

    group: Mapped["Group"] = relationship(
        "backend.models.edumanage.group.Group",
        back_populates="sessions", lazy="raise")

    teacher: Mapped["Teacher"] = relationship(
        "backend.models.edumanage.teacher.Teacher",
        back_populates="sessions", lazy="raise")

    course: Mapped["Course"] = relationship(
        "backend.models.edumanage.course.Course",
        back_populates="sessions", lazy="raise")

    student_attendance: Mapped[List["StudentAttendance"]] = relationship(
        "backend.models.edumanage.student_attendance.StudentAttendance",
        back_populates="session",
        cascade="all, delete-orphan", lazy="raise")

    teacher_attendance: Mapped[List["TeacherAttendance"]] = relationship(
        "backend.models.edumanage.teacher_attendance.TeacherAttendance",
        back_populates="session",
        cascade="all, delete-orphan", lazy="raise")

    tasks: Mapped[List["Task"]] = relationship(
        "backend.models.edumanage.task.Task",
        back_populates="session",
    )
