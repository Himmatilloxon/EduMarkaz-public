import uuid
from datetime import datetime, time
from typing import TYPE_CHECKING, List

from sqlalchemy import ForeignKey, Enum, DateTime, Time, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import ScheduleStatus, WeekDays

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumanage_backend.app.models.group import Group
    from edumanage_backend.app.models.teacher import Teacher
    from edumanage_backend.app.models.session import Session


class Schedule(Base):
    __tablename__ = "schedules"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    group_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("edumanage.groups.id"), nullable=False)

    # Only time of day, no full date
    day_of_week: Mapped[WeekDays] = mapped_column(Enum(WeekDays, name="weekday"), nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)

    status: Mapped[ScheduleStatus] = mapped_column(
        Enum(ScheduleStatus, name="schedulestatus"),
        default=ScheduleStatus.active,
        nullable=False
    )

    creator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        nullable=False
    )
    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("edumanage.teachers.id", ondelete="CASCADE"),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    # Relationships
    teacher: Mapped["Teacher"] = relationship("backend.models.edumanage.teacher.Teacher", back_populates="schedules", lazy="raise")
    creator: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="schedules", lazy="raise")
    group: Mapped["Group"] = relationship("backend.models.edumanage.group.Group", back_populates="schedules", lazy="raise")

    sessions: Mapped[List["Session"]] = relationship(
        "backend.models.edumanage.session.Session",
        back_populates="schedule",
        cascade="all, delete-orphan", lazy="raise")
