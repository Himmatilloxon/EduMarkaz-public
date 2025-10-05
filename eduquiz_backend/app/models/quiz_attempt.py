import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Integer, ForeignKey, DateTime, JSON, func, Float, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from eduquiz_backend.app.models.quiz import Quiz


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    __table_args__ = {"schema": "eduquiz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    submitted_answers: Mapped[dict] = mapped_column(JSON, nullable=False)
    # { "question_id": [indexes] }

    total_questions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    correct_answers_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    percentage: Mapped[float | None] = mapped_column(Float, nullable=True)

    attempt_number: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Either user_id (registered) or guest_nickname (unregistered)
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=True)
    nickname: Mapped[str | None] = mapped_column(String, nullable=True)

    quiz_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("eduquiz.quizzes.id", ondelete="CASCADE"))

    quiz: Mapped["Quiz"] = relationship("backend.models.eduquiz.quiz.Quiz", back_populates="attempts", foreign_keys=[quiz_id], lazy="raise")
    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="quiz_attempts", foreign_keys=[user_id], lazy="raise")
