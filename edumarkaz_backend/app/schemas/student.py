import uuid

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class StudentBase(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    profile_image: Optional[str] = None

class StudentShortResponse(BaseModel):
    id: uuid.UUID
    name: Optional[str]
    profile_image: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class StudentCreate(StudentBase):
    id: uuid.UUID  # Required if linked to an existing User

class StudentUpdate(StudentBase):
    id: Optional[uuid.UUID] = None

class StudentResponse(StudentBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
