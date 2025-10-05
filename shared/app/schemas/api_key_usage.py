from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
import uuid

class APIKeyBase(BaseModel):
    api_key: str = Field(..., min_length=10)

class APIKeyCreate(APIKeyBase):
    pass

class APIKeyResponse(APIKeyBase):
    id: uuid.UUID
    usage_count: int
    active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class APIKeyToggle(BaseModel):
    active: bool

class APIKeyResetUsage(BaseModel):
    usage_count: int = 0
