import uuid
from typing import List
from pydantic import BaseModel, ConfigDict


class QuestionBase(BaseModel):
    text: str
    options: List[str]
    correct_answers_indexes: List[int]


class QuestionCreate(QuestionBase):
    pass


class QuestionRead(QuestionBase):
    id: uuid.UUID

    model_config = ConfigDict(from_attributes=True)