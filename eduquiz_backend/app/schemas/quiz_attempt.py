from typing import Dict, List, Optional
import uuid
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class QuizAttemptBase(BaseModel):
    submitted_answers: Dict[uuid.UUID, List[int]] = Field(
        ..., description="Mapping of question_id -> list of selected answer indexes"
    )
    nickname: Optional[str] = None


class QuizAttemptCreate(QuizAttemptBase):
    pass


class QuizAttemptRead(QuizAttemptBase):
    id: uuid.UUID
    user_id: Optional[uuid.UUID] = None
    quiz_id: uuid.UUID
    total_questions: Optional[int]
    correct_answers_count: Optional[int]
    percentage: Optional[float]
    attempt_number: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
