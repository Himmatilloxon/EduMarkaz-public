import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import String, ForeignKey, Text, Enum, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import GroupStatus
from edumanage_backend.app.models.associations import group_student_association

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumanage_backend.app.models.course import Course
    from edumanage_backend.app.models.student import Student
    from edumanage_backend.app.models.schedule import Schedule
    from edumanage_backend.app.models.session import Session


class Group(Base):
    __tablename__ = "groups"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    status: Mapped[GroupStatus] = mapped_column(Enum(GroupStatus, name="groupstatus"), default=GroupStatus.active)

    creator_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),
                                                  ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),
                                                 ForeignKey("edumanage.courses.id", ondelete="CASCADE"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    # Relationships
    creator: Mapped["User"] = relationship("backend.models.auth.users.User", lazy="raise")
    course: Mapped["Course"] = relationship("backend.models.edumanage.course.Course", back_populates="groups", lazy="raise")

    students: Mapped[List["Student"]] = relationship(
        "backend.models.edumanage.student.Student",
        secondary=group_student_association,
        back_populates="groups", lazy="raise")

    schedules: Mapped[List["Schedule"]] = relationship(
        "backend.models.edumanage.schedule.Schedule",
        back_populates="group", lazy="raise")

    sessions: Mapped[List["Session"]] = relationship(
        "backend.models.edumanage.session.Session",
        back_populates="group", lazy="raise"
    )
