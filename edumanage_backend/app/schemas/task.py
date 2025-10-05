import uuid
from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict

from shared.enums import TaskType, TaskStatus


class TaskBase(BaseModel):
    """Base schema for Task with common fields"""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    due_date: Optional[date] = None
    type: TaskType = TaskType.quiz
    max_score: Optional[int] = None
    task_link: Optional[str] = None
    status: TaskStatus = TaskStatus.active


class TaskCreate(TaskBase):
    """Schema for creating a new Task"""
    course_id: uuid.UUID
    teacher_id: uuid.UUID
    session_id: Optional[uuid.UUID] = None
    quiz_id: Optional[uuid.UUID] = None


class TaskUpdate(BaseModel):
    """Schema for updating a Task"""
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[date] = None
    type: Optional[TaskType] = TaskType.quiz
    max_score: Optional[int] = None
    task_link: Optional[str] = None
    status: Optional[TaskStatus] = TaskStatus.active
    session_id: Optional[uuid.UUID] = None
    quiz_id: Optional[uuid.UUID] = None


class TaskResponse(TaskBase):
    """Schema for Task response"""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    course_id: uuid.UUID
    teacher_id: uuid.UUID
    session_id: Optional[uuid.UUID]
    quiz_id: Optional[uuid.UUID]
    created_at: datetime
    updated_at: datetime
    submissions_count: Optional[int] = None


class TaskWithRelations(TaskResponse):
    """Schema for Task with full relationships"""
    course: Optional["CourseResponse"] = None
    teacher: Optional["TeacherResponse"] = None
    session: Optional["SessionResponse"] = None
    submissions: List["TaskSubmissionResponse"] = []


# avoid circulars
from edumanage_backend.app.schemas.course import CourseResponse
from edumanage_backend.app.schemas.teacher import TeacherResponse
from edumanage_backend.app.schemas.session import SessionResponse
from edumanage_backend.app.schemas.task_submission import TaskSubmissionResponse

TaskWithRelations.model_rebuild()
