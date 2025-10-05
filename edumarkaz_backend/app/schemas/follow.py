from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict

class FollowBase(BaseModel):
    followed_id: UUID  # The user being followed

    model_config = ConfigDict(from_attributes=True)

class FollowCreate(FollowBase):
    pass  # You only need to provide followed_id when creating

class FollowOut(FollowBase):
    id: UUID
    follower_id: UUID  # The user who follows
    created_at: datetime

class FollowCountResponse(FollowBase):
    count: int