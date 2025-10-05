import uuid

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List

from shared.enums import UzbRegions, CenterBillingMode
from edumarkaz_backend.app.schemas.billing_mode.subscription import SubscriptionOut
from edumarkaz_backend.app.schemas.teacher import TeacherShortResponse
from shared.app.schemas.auth.users import UserShortResponse


# === Base ===
class EducationCenterBase(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    instagram: Optional[str] = None
    telegram: Optional[str] = None
    rating: float = Field(default=0.0, ge=0.0, le=5.0)
    score: float = Field(default=0.0, ge=0.0, le=100.0)
    region: UzbRegions = Field(default=UzbRegions.unknown)
    profile_image: Optional[str] = None


# === Short View ===
class EducationCenterShort(BaseModel):
    id: uuid.UUID
    name: Optional[str] = None
    profile_image: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# === Create & Update ===
class EducationCenterCreate(EducationCenterBase):
    pass

class EducationCenterUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    instagram: Optional[str] = None
    telegram: Optional[str] = None
    rating: Optional[float] = Field(default=0, ge=0.0, le=5.0)
    score: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    region: Optional[UzbRegions] = None
    profile_image: Optional[str] = None


# === Basic Response ===
class EducationCenterResponse(EducationCenterBase):
    id: uuid.UUID
    user: Optional[UserShortResponse] = None
    billing_mode: CenterBillingMode
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# === Detailed Response ===
class EducationCenterDetail(EducationCenterResponse):
    teachers: Optional[List[TeacherShortResponse]] = None
    billing_mode: CenterBillingMode


# === Location Only ===
class EducationCenterLocation(BaseModel):
    id: uuid.UUID
    name: Optional[str] = None
    longitude: Optional[str] = None
    latitude: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# === Score Only ===
class EducationCenterScoreResponse(BaseModel):
    id: uuid.UUID
    score: float

    model_config = ConfigDict(from_attributes=True)

class EducationCenterBillingMode(BaseModel):
    id: uuid.UUID
    billing_mode: CenterBillingMode
    subscription: Optional[SubscriptionOut] = None

    model_config = ConfigDict(from_attributes=True)