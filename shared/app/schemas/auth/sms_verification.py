from pydantic import BaseModel, field_validator
from shared.utils.phone_utils import format_phone_number

# Shared regex for Uzbekistan phone number
uz_phone_regex = r"^\+998[-\s()]*\d{2}[-\s()]*\d{3}[-\s()]*\d{2}[-\s()]*\d{2}$"


class SendSMSRequest(BaseModel):
    phone_number: str

    @field_validator("phone_number", mode="before")
    @classmethod
    def normalize_phone_number(cls, value):
        return format_phone_number(value, None)


class ValidateCodeRequest(BaseModel):
    phone_number: str
    verification_code: str

    @field_validator("phone_number", mode="before")
    @classmethod
    def normalize_phone_number(cls, value):
        return format_phone_number(value, None)


class VerifyCodeRequest(BaseModel):
    phone_number: str
    username: str
    password: str
    user_type: str
    verification_code: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return value

    @field_validator("phone_number", mode="before")
    @classmethod
    def normalize_phone_number(cls, value):
        return format_phone_number(value, None)
