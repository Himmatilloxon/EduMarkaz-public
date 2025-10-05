import uuid
from datetime import datetime, time
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

from shared.enums import WeekDays, ScheduleStatus


class ScheduleBase(BaseModel):
    """Base schema with common fields"""
    group_id: uuid.UUID
    day_of_week: WeekDays
    start_time: time
    end_time: time
    teacher_id: uuid.UUID


class ScheduleCreate(ScheduleBase):
    """Schema for creating schedule"""
    creator_id: uuid.UUID


class ScheduleUpdate(BaseModel):
    """Schema for updating schedule"""
    day_of_week: Optional[WeekDays] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    status: Optional[ScheduleStatus] = None
    teacher_id: Optional[uuid.UUID] = None


class ScheduleResponse(ScheduleBase):
    """Schema for schedule response"""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: ScheduleStatus
    creator_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class ScheduleWithRelations(ScheduleResponse):
    """Schema with related objects"""
    teacher: Optional["TeacherResponse"] = None
    creator: Optional["UserResponse"] = None
    group: Optional["GroupResponse"] = None
    sessions: List["SessionResponse"] = []


# imports placed at bottom to avoid circulars
from edumanage_backend.app.schemas.teacher import TeacherResponse
from shared.app.schemas.auth.users import UserResponse
from edumanage_backend.app.schemas.group import GroupResponse
from edumanage_backend.app.schemas.session import SessionResponse

# update forward refs
ScheduleWithRelations.model_rebuild()
