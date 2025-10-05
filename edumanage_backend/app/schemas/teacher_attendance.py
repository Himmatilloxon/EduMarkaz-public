import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class TeacherAttendanceBase(BaseModel):
    session_id: uuid.UUID
    teacher_id: uuid.UUID
    status: str = "pending"
    note: Optional[str] = None


class TeacherAttendanceCreate(TeacherAttendanceBase):
    pass


class TeacherAttendanceUpdate(BaseModel):
    status: Optional[str] = None
    note: Optional[str] = None


class TeacherAttendanceResponse(TeacherAttendanceBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
