import uuid
from datetime import datetime
from typing import List, TYPE_CHECKING

from sqlalchemy import String, Integer, Boolean, ForeignKey, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from eduquiz_backend.app.models.question import Question
    from eduquiz_backend.app.models.quiz_attempt import QuizAttempt
    from edumanage_backend.app.models.task import Task


class Quiz(Base):
    __tablename__ = "quizzes"
    __table_args__ = {"schema": "eduquiz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    title: Mapped[str] = mapped_column(String, nullable=False)
    course_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("edumanage.courses.id", ondelete="SET NULL"))

    timer_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    terminate_after_timer: Mapped[bool] = mapped_column(Boolean, default=False)
    show_correct_answers_after_submission: Mapped[bool] = mapped_column(Boolean, default=True)
    front_image: Mapped[str | None] = mapped_column(String, nullable=True)  # store URL or path

    multi_attempt: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # relations
    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"))
    owner: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="quizzes",
                                         foreign_keys=[owner_id], lazy="raise")

    questions: Mapped[List["Question"]] = relationship(
        "backend.models.eduquiz.question.Question",
        back_populates="quiz",
        cascade="all, delete-orphan",
        lazy="raise"
    )
    attempts: Mapped[List["QuizAttempt"]] = relationship(
        "backend.models.eduquiz.quiz_attempt.QuizAttempt",
        back_populates="quiz",
        cascade="all, delete-orphan",
        lazy="raise"
    )

    tasks: Mapped[List["Task"]] = relationship(
        "backend.models.edumanage.task.Task",
        back_populates="quiz"
    )
