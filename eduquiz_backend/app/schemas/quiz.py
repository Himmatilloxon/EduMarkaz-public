import uuid
from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime

from eduquiz_backend.app.schemas.question import QuestionCreate, QuestionRead


class QuizBase(BaseModel):
    title: str
    course_id: Optional[uuid.UUID] = None
    timer_minutes: Optional[int] = None
    terminate_after_timer: bool = False
    show_correct_answers_after_submission: bool = True
    front_image: Optional[str] = None
    multi_attempt: Optional[bool] = None


class QuizCreate(QuizBase):
    questions: List[QuestionCreate] = []


class QuizRead(QuizBase):
    id: uuid.UUID
    owner_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    questions: List[QuestionRead] = []

    model_config = ConfigDict(from_attributes=True)