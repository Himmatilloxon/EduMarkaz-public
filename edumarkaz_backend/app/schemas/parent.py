import uuid

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class ParentBase(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    profile_image: Optional[str] = None

class ParentCreate(ParentBase):
    id: uuid.UUID

class ParentUpdate(ParentBase):
    id: Optional[uuid.UUID] = None

class ParentResponse(ParentBase):
    id: uuid.UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
