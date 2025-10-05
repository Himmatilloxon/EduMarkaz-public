import uuid

from pydantic import BaseModel, model_validator, ConfigDict, UUID4
from typing import Optional, Dict, Any, List
from datetime import datetime

from shared.enums import NotificationType, NotificationAudience
from shared.app.schemas.auth.users import UserShortResponse
from shared.utils.notification_message import get_notification_message


class NotificationBase(BaseModel):
    recipient_id:  Optional[UUID4] = None
    sender_id: Optional[UUID4] = None
    notification_type: NotificationType
    audience: Optional[NotificationAudience] = None
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None

    @model_validator(mode="after")
    def set_message(self) -> "NotificationBase":
        self.message = get_notification_message(self.notification_type, self.data)
        return self

class NotificationCreate(NotificationBase):
    pass


class NotificationRead(NotificationBase):
    id: uuid.UUID
    is_read: bool
    created_at: datetime

    sender: Optional[UserShortResponse] = None
    recipient: Optional[UserShortResponse] = None

    model_config = ConfigDict(from_attributes=True)

class NotificationsResponse(BaseModel):
    notifications: List[NotificationRead]
    total: int

