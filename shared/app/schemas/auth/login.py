from pydantic import BaseModel


class LoginRequest(BaseModel):
    identifier: str  # Can be either username or phone number
    password: str