from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime

from shared.enums import ReviewTargetType
from shared.app.schemas.auth.users import UserShortResponse


class ReviewBase(BaseModel):
    reviewed_id: UUID
    reviewed_type: ReviewTargetType
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None

class ReviewCreate(ReviewBase):
    pass

class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None

class ReviewOut(ReviewBase):
    id: UUID
    user: UserShortResponse
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)