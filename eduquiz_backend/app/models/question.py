import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base

if TYPE_CHECKING:
    from eduquiz_backend.app.models.quiz import Quiz

class Question(Base):
    __tablename__ = "questions"
    __table_args__ = {"schema": "eduquiz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    text: Mapped[str] = mapped_column(String, nullable=False)
    options: Mapped[list[str]] = mapped_column(JSON, nullable=False)  # list of strings
    correct_answers_indexes: Mapped[list[int]] = mapped_column(JSON, nullable=False)  # list of indexes

    quiz_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("eduquiz.quizzes.id", ondelete="CASCADE"))
    quiz: Mapped["Quiz"] = relationship("backend.models.eduquiz.quiz.Quiz", back_populates="questions", foreign_keys=[quiz_id], lazy="raise")
