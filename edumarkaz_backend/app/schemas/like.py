from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime

from shared.enums import LikeTargetType


class LikeBase(BaseModel):
    target_id: UUID
    target_type: LikeTargetType

class LikeOut(BaseModel):
    id: UUID
    user_id: UUID
    target_id: UUID
    target_type: LikeTargetType
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LikeCreate(LikeBase):
    pass