import uuid
from datetime import datetime, date, time
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class SessionBase(BaseModel):
    group_id: uuid.UUID
    teacher_id: uuid.UUID
    course_id: uuid.UUID
    date: date
    start_time: time
    end_time: time


class SessionCreate(SessionBase):
    schedule_id: Optional[uuid.UUID] = None


class SessionUpdate(BaseModel):
    date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    status: Optional[str] = None
    teacher_id: Optional[uuid.UUID] = None


class SessionResponse(SessionBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: str
    schedule_id: Optional[uuid.UUID]
    created_at: datetime
    updated_at: datetime


class SessionWithRelations(SessionResponse):
    teacher: Optional["TeacherResponse"] = None
    group: Optional["GroupResponse"] = None
    course: Optional["CourseResponse"] = None

    # relationships
    tasks: List["TaskResponse"] = []
    student_attendance: List["StudentAttendanceResponse"] = []
    teacher_attendance: List["TeacherAttendanceResponse"] = []


# imports at bottom to avoid circulars
from edumanage_backend.app.schemas.group import GroupResponse
from edumanage_backend.app.schemas.course import CourseResponse
from edumanage_backend.app.schemas.teacher import TeacherResponse
from edumanage_backend.app.schemas.task import TaskResponse
from edumanage_backend.app.schemas.student_attendance import StudentAttendanceResponse
from edumanage_backend.app.schemas.teacher_attendance import TeacherAttendanceResponse

SessionWithRelations.model_rebuild()
