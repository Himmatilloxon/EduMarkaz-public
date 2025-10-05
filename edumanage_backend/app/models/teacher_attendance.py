import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, DateTime, Enum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import AttendanceStatus

if TYPE_CHECKING:
    from edumanage_backend.app.models.teacher import Teacher
    from edumanage_backend.app.models.session import Session


class TeacherAttendance(Base):
    __tablename__ = "teacher_attendance"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.sessions.id", ondelete="CASCADE"), nullable=False
    )
    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.teachers.id", ondelete="CASCADE"), nullable=False
    )

    status: Mapped[AttendanceStatus] = mapped_column(
        Enum(AttendanceStatus, name="teacher_attendance_status"), default=AttendanceStatus.pending, nullable=False
    )
    note: Mapped[str | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    # Relationship
    teacher: Mapped["Teacher"] = relationship("backend.models.edumanage.teacher.Teacher", back_populates="teacher_attendance", lazy="raise")

    session: Mapped["Session"] = relationship("backend.models.edumanage.session.Session", back_populates="teacher_attendance", lazy="raise")