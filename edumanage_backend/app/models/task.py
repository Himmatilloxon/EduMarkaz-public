import uuid
from datetime import datetime, date
from typing import List, TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text, Date, Enum, Integer, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import TaskType, TaskStatus

if TYPE_CHECKING:
    from edumanage_backend.app.models.task_submission import TaskSubmission


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Relations
    course_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.courses.id", ondelete="CASCADE"), nullable=False
    )
    session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.sessions.id", ondelete="CASCADE"), nullable=True
    )  # null = course-wide task
    teacher_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.teachers.id", ondelete="CASCADE"), nullable=False
    )

    # Core fields
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    type: Mapped[TaskType] = mapped_column(Enum(TaskType, name="tasktype"), nullable=False)
    max_score: Mapped[int | None] = mapped_column(Integer, nullable=True)

    task_link: Mapped[str | None] = mapped_column(String, nullable=True)

    quiz_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("eduquiz.quizzes.id", ondelete="SET NULL"),
        nullable=True
    )

    # Metadata
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, name="taskstatus"), default=TaskStatus.active, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    # Relationships
    course = relationship("backend.models.edumanage.course.Course", back_populates="tasks")
    session = relationship("backend.models.edumanage.session.Session", back_populates="tasks")
    teacher = relationship("backend.models.edumanage.teacher.Teacher", back_populates="tasks")

    submissions: Mapped[List["TaskSubmission"]] = relationship(
    "backend.models.edumanage.task_submission.TaskSubmission", back_populates="task", cascade="all, delete-orphan"
    )

    quiz = relationship("backend.models.eduquiz.quiz.Quiz", back_populates="tasks")
