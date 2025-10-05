import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class StudentAttendanceBase(BaseModel):
    session_id: uuid.UUID
    student_id: uuid.UUID
    status: str = "pending"
    note: Optional[str] = None


class StudentAttendanceCreate(StudentAttendanceBase):
    pass


class StudentAttendanceUpdate(BaseModel):
    status: Optional[str] = None
    note: Optional[str] = None


class StudentAttendanceResponse(StudentAttendanceBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
