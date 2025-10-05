from typing import Optional
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict

from shared.app.schemas.auth.users import UserOutwithImage


class ChatBase(BaseModel):
    user1_id: UUID
    user2_id: UUID

class ChatCreate(BaseModel):
    peer_id: UUID  # Only needed from frontend to initiate a chat

class ChatOut(ChatBase):
    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ChatPreview(BaseModel):
    chat_id: UUID
    interlocutor: UserOutwithImage
    last_message: Optional[str]
    last_message_time: Optional[datetime]
    unread_count: int

class ChatUserStatus(BaseModel):
    user: UserOutwithImage
    is_online: bool
    model_config = ConfigDict(from_attributes=True)