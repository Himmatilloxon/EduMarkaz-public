import uuid

from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime, date
from typing import Optional

from shared.enums import AchievementStatus, IssuerType
from shared.app.schemas.auth.users import UserShortResponse


class AchievementBase(BaseModel):
    title: str
    description: Optional[str] = None
    date_awarded: Optional[date] = None
    issuer_type: IssuerType = IssuerType.undefined
    evidence_id: Optional[str] = None
    status: AchievementStatus = AchievementStatus.unverified
    user_id: Optional[uuid.UUID] = None

class AchievementShort(BaseModel):
    id: uuid.UUID
    name: Optional[str]

    model_config = ConfigDict(from_attributes=True)

class AchievementCreate(AchievementBase):
    pass

class AchievementUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    date_awarded: Optional[date] = None
    evidence_id: Optional[str] = None
    issuer_type: Optional[IssuerType] = None
    status: Optional[AchievementStatus] = None

class AchievementResponse(AchievementBase):
    id: uuid.UUID
    title: str
    description: Optional[str] = None
    date_awarded: date | None = Field(default=None)
    issuer_type: Optional[IssuerType] = None
    status: Optional[AchievementStatus] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    user: Optional[UserShortResponse] = None

    model_config = ConfigDict(from_attributes=True)