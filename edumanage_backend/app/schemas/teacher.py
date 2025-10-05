import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

from shared.enums import CourseCategoryType


class TeacherBase(BaseModel):
    """Base schema for Teacher with common fields"""
    name: Optional[str] = None
    surname: Optional[str] = None
    specialization: CourseCategoryType = CourseCategoryType.undefined
    experience: Optional[int] = Field(None, ge=0)
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: bool = True
    profile_image: Optional[str] = None


class TeacherCreate(TeacherBase):
    """Schema for creating a new Teacher"""
    user_id: uuid.UUID = Field(..., description="ID of the user who will be this teacher")
    name: str = Field(..., min_length=1, max_length=255)
    surname: str = Field(..., min_length=1, max_length=255)


class TeacherUpdate(BaseModel):
    """Schema for updating a Teacher"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    surname: Optional[str] = Field(None, min_length=1, max_length=255)
    specialization: Optional[CourseCategoryType] = None
    experience: Optional[int] = Field(None, ge=0)
    bio: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    is_local: Optional[bool] = None
    profile_image: Optional[str] = None


class TeacherResponse(TeacherBase):
    """Schema for Teacher response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    # Optional relationships (loaded when needed)
    courses_count: Optional[int] = None
    students_count: Optional[int] = None


class TeacherWithRelations(TeacherResponse):
    """Schema for Teacher with full relationships"""
    education_centers: List["EducationCenterResponse"] = []
    courses: List["CourseResponse"] = []
    tasks: List["TaskResponse"] = []
    sessions: List["SessionResponse"] = []


# Import here to avoid circular imports
from edumanage_backend.app.schemas.education_center import EducationCenterResponse
from edumanage_backend.app.schemas.course import CourseResponse
from edumanage_backend.app.schemas.task import TaskResponse
from edumanage_backend.app.schemas.session import SessionResponse

# Update forward references
TeacherWithRelations.model_rebuild()
