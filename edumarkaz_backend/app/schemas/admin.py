import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


# Base Schema for Admin
class AdminBase(BaseModel):
    name: Optional[str] = Field(None, json_schema_extra={"example" : "John"})
    surname: Optional[str] = Field(None, json_schema_extra={"example" : "Doe"})
    bio: Optional[str] = Field(None, json_schema_extra={"example" : "Platform administrator managing users and permissions"})


# Schema for Creating an Admin
class AdminCreate(AdminBase):
    user_id: uuid.UUID  # Assigning a user as an admin


# Schema for Updating an Admin
class AdminUpdate(AdminBase):
    pass  # No mandatory fields, all fields are optional


# Schema for Admin Response
class AdminResponse(AdminBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Schema for Paginated Response
class PaginatedAdminResponse(BaseModel):
    total: int
    page: int
    size: int
    admins: list[AdminResponse]
