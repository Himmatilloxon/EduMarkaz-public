import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

from shared.enums import GroupStatus


class GroupBase(BaseModel):
    """Base schema for Group with common fields"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: GroupStatus = GroupStatus.active


class GroupCreate(GroupBase):
    """Schema for creating a new Group"""
    creator_id: uuid.UUID = Field(..., description="ID of the user creating this group")
    course_id: uuid.UUID = Field(..., description="ID of the course this group belongs to")


class GroupUpdate(BaseModel):
    """Schema for updating a Group"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[GroupStatus] = None


class GroupResponse(GroupBase):
    """Schema for Group response"""
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    creator_id: uuid.UUID
    course_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    
    # Optional relationships (loaded when needed)
    students_count: Optional[int] = None


class GroupWithRelations(GroupResponse):
    """Schema for Group with full relationships"""
    course: Optional["CourseResponse"] = None
    students: List["StudentResponse"] = []


# Import here to avoid circular imports
from edumanage_backend.app.schemas.course import CourseResponse
from edumanage_backend.app.schemas.student import StudentResponse

# Update forward references
GroupWithRelations.model_rebuild()
