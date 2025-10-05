import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

from shared.enums import UzbRegions


class EducationCenterBase(BaseModel):
    """Base schema for EducationCenter with common fields"""
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = Field(None, max_length=255)
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    email: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=255)
    instagram: Optional[str] = Field(None, max_length=255)
    telegram: Optional[str] = Field(None, max_length=255)
    region: UzbRegions = UzbRegions.unknown
    radius: Optional[int] = Field(None, ge=0)
    profile_image: Optional[str] = None


class EducationCenterCreate(EducationCenterBase):
    """Schema for creating a new EducationCenter"""
    name: str = Field(..., min_length=1, max_length=255)
    user_id: uuid.UUID = Field(..., description="ID of the user who will manage this center")


class EducationCenterUpdate(BaseModel):
    """Schema for updating an EducationCenter"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    address: Optional[str] = Field(None, max_length=255)
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    email: Optional[str] = Field(None, max_length=255)
    website: Optional[str] = Field(None, max_length=255)
    instagram: Optional[str] = Field(None, max_length=255)
    telegram: Optional[str] = Field(None, max_length=255)
    region: Optional[UzbRegions] = None
    radius: Optional[int] = Field(None, ge=0)
    profile_image: Optional[str] = None


class EducationCenterResponse(EducationCenterBase):
    """Schema for EducationCenter response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    # Optional relationships (loaded when needed)
    teachers_count: Optional[int] = None
    students_count: Optional[int] = None
    courses_count: Optional[int] = None


class EducationCenterListResponse(BaseModel):
    """Schema for paginated EducationCenter list response"""
    items: List[EducationCenterResponse]
    total: int
    page: int
    size: int
    pages: int


class EducationCenterWithRelations(EducationCenterResponse):
    """Schema for EducationCenter with full relationships"""
    teachers: List["TeacherResponse"] = []
    students: List["StudentResponse"] = []
    courses: List["CourseResponse"] = []


# Import here to avoid circular imports
from edumanage_backend.app.schemas.teacher import TeacherResponse
from edumanage_backend.app.schemas.student import StudentResponse
from edumanage_backend.app.schemas.course import CourseResponse

# Update forward references
EducationCenterWithRelations.model_rebuild()
