import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

from shared.enums import CourseStatus, CourseCategoryType, UzbRegions


class CourseBase(BaseModel):
    """Base schema for Course with common fields"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    category_type: CourseCategoryType = CourseCategoryType.all
    price: int = Field(default=0, ge=0)
    discount: int = Field(default=0, ge=0)
    duration: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    region: UzbRegions = UzbRegions.unknown
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    youtube_url: Optional[str] = None
    status: CourseStatus = CourseStatus.active


class CourseCreate(CourseBase):
    """Schema for creating a new Course"""
    creator_id: uuid.UUID = Field(..., description="ID of the user creating this course")
    teacher_id: uuid.UUID = Field(..., description="ID of the teacher assigned to this course")


class CourseUpdate(BaseModel):
    """Schema for updating a Course"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category_type: Optional[CourseCategoryType] = None
    price: Optional[int] = Field(None, ge=0)
    discount: Optional[int] = Field(None, ge=0)
    duration: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    region: Optional[UzbRegions] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    youtube_url: Optional[str] = None
    status: Optional[CourseStatus] = None
    teacher_id: Optional[uuid.UUID] = None


class CourseResponse(CourseBase):
    """Schema for Course response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    creator_id: uuid.UUID
    teacher_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    # Optional relationships (loaded when needed)
    groups_count: Optional[int] = None
    tasks_count: Optional[int] = None
    sessions_count: Optional[int] = None


class CourseWithRelations(CourseResponse):
    """Schema for Course with full relationships"""
    teacher: Optional["TeacherResponse"] = None
    groups: List["GroupResponse"] = []
    tasks: List["TaskResponse"] = []
    sessions: List["SessionResponse"] = []


# Import here to avoid circular imports
from edumanage_backend.app.schemas.teacher import TeacherResponse
from edumanage_backend.app.schemas.group import GroupResponse
from edumanage_backend.app.schemas.task import TaskResponse
from edumanage_backend.app.schemas.session import SessionResponse

# Update forward references
CourseWithRelations.model_rebuild()
