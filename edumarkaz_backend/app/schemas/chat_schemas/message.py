from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class MessageBase(BaseModel):
    text: str

class MessageCreate(MessageBase):
    pass  # only "text" required for now

class MessageOut(BaseModel):
    id: UUID
    chat_id: UUID
    sender_id: UUID
    recipient_id: UUID
    text: str
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
