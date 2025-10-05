import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

from shared.enums import SubmissionStatus


class TaskSubmissionBase(BaseModel):
    """Base schema for TaskSubmission with common fields"""
    submission_link: Optional[str] = None   # file or URL
    answer_text: Optional[str] = None       # optional written answer
    score: Optional[int] = Field(None, ge=0)
    feedback: Optional[str] = None
    status: SubmissionStatus = SubmissionStatus.submitted
    is_latest: bool = True


class TaskSubmissionCreate(TaskSubmissionBase):
    """Schema for creating a new TaskSubmission"""
    task_id: uuid.UUID = Field(..., description="ID of the task being submitted")
    student_id: uuid.UUID = Field(..., description="ID of the student submitting")


class TaskSubmissionUpdate(BaseModel):
    """Schema for updating a TaskSubmission"""
    submission_link: Optional[str] = None
    answer_text: Optional[str] = None
    score: Optional[int] = Field(None, ge=0)
    feedback: Optional[str] = None
    status: Optional[SubmissionStatus] = None
    is_latest: Optional[bool] = None


class TaskSubmissionResponse(TaskSubmissionBase):
    """Schema for TaskSubmission response"""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    task_id: uuid.UUID
    student_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class TaskSubmissionWithRelations(TaskSubmissionResponse):
    """Schema for TaskSubmission with full relationships"""
    task: Optional["TaskResponse"] = None
    student: Optional["StudentResponse"] = None


# Import here to avoid circular imports
from edumanage_backend.app.schemas.task import TaskResponse
from edumanage_backend.app.schemas.student import StudentResponse

# Update forward references
TaskSubmissionWithRelations.model_rebuild()
