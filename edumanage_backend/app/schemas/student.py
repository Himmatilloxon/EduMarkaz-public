import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class StudentBase(BaseModel):
    """Base schema for Student with common fields"""
    name: Optional[str] = None
    surname: Optional[str] = None
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: bool = True
    profile_image: Optional[str] = None


class StudentCreate(StudentBase):
    """Schema for creating a new Student"""
    user_id: uuid.UUID = Field(..., description="ID of the user who will be this student")
    name: str = Field(..., min_length=1, max_length=255)
    surname: str = Field(..., min_length=1, max_length=255)


class StudentUpdate(BaseModel):
    """Schema for updating a Student"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    surname: Optional[str] = Field(None, min_length=1, max_length=255)
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: Optional[bool] = None
    profile_image: Optional[str] = None


class StudentResponse(StudentBase):
    """Schema for Student response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    # Optional relationships (loaded when needed)
    groups_count: Optional[int] = None
    submissions_count: Optional[int] = None


class StudentWithRelations(StudentResponse):
    """Schema for Student with full relationships"""
    education_centers: List["EducationCenterResponse"] = []
    groups: List["GroupResponse"] = []
    submissions: List["TaskSubmissionResponse"] = []


# Import here to avoid circular imports
from edumanage_backend.app.schemas.education_center import EducationCenterResponse
from edumanage_backend.app.schemas.group import GroupResponse
from edumanage_backend.app.schemas.task_submission import TaskSubmissionResponse

# Update forward references
StudentWithRelations.model_rebuild()
