# eduquiz_backend/app/models/user_relationships.py
from sqlalchemy.orm import relationship
from shared.app.models.auth.users import User

def attach_eduquiz_relationships():
    User.quizzes = relationship(
        "eduquiz_backend.app.models.quiz.Quiz",
        back_populates="owner",
        cascade="all, delete-orphan",
        lazy="raise",
    )
    User.quiz_attempts = relationship(
        "eduquiz_backend.app.models.quiz_attempt.QuizAttempt",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="raise",
    )