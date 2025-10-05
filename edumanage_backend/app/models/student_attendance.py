import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, DateTime, Enum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import AttendanceStatus

if TYPE_CHECKING:
    from edumanage_backend.app.models.student import Student
    from edumanage_backend.app.models.session import Session


class StudentAttendance(Base):
    __tablename__ = "student_attendance"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.sessions.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.students.id", ondelete="CASCADE"), nullable=False
    )

    status: Mapped[AttendanceStatus] = mapped_column(
        Enum(AttendanceStatus, name="student_attendance_status"), default=AttendanceStatus.pending, nullable=False
    )
    note: Mapped[str | None] = mapped_column(nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    # Relationship
    student: Mapped["Student"] = relationship(
        "backend.models.edumanage.student.Student",
        back_populates="student_attendance",
        lazy="raise")

    session: Mapped["Session"] = relationship(
        "backend.models.edumanage.session.Session",
        back_populates="student_attendance",
        lazy="raise")