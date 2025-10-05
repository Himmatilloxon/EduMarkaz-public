from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime

from shared.enums import SavedTargetType

class SavedCreate(BaseModel):
    target_id: UUID
    target_type: SavedTargetType

class SavedOut(BaseModel):
    id: UUID
    user_id: UUID
    target_id: UUID
    target_type: SavedTargetType
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
