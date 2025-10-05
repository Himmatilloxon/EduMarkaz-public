import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, constr, field_validator, UUID4

from shared.enums import UserType, UserStatus
from shared.utils.phone_utils import format_phone_number  # Import utility function

# User Models
class UserCreate(BaseModel):
    phone_number: str
    username: str
    password: str
    user_type: UserType
    user_status: UserStatus = UserStatus.active  # Default to active

class UserResponse(BaseModel):
    id: uuid.UUID
    phone_number: str
    username: str
    user_type: UserType
    user_status: UserStatus
    created_at: Optional[datetime] = None

    access_token: Optional[str] = None
    token_type: Optional[str] = "bearer"

    model_config = ConfigDict(from_attributes=True)

class UserUpdate(BaseModel):
    phone_number: Optional[constr(pattern=r"^\+998[-\s()]*\d{2}[-\s()]*\d{3}[-\s()]*\d{2}[-\s()]*\d{2}$")] = None
    username: Optional[str] = None
    password: Optional[str] = None
    user_status: Optional[UserStatus] = None

    @field_validator("phone_number", mode="before")
    @classmethod
    def format_phone_number(cls, value):
        return format_phone_number(value, None)  # Use the utility function

class UserOut(BaseModel):
    username: str
    phone_number: str
    user_type: UserType

    model_config = ConfigDict(from_attributes=True)


class UserShortResponse(BaseModel):
    id: UUID4
    username: str
    phone_number: str
    user_type: UserType

    model_config = ConfigDict(from_attributes=True)

class UserOutwithImage(BaseModel):
    id: UUID4
    username: str
    phone_number: str
    profile_image_url: str

    model_config = ConfigDict(from_attributes=True)