from uuid import UUID
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict

from shared.enums import FileTargetType


class FileUploadBase(BaseModel):
    filename: str
    path: Optional[str] = None
    type: Optional[str] = None  # e.g., image, pdf, etc.
    target_id: Optional[UUID] = None
    target_type: Optional[FileTargetType] = None  # e.g., 'course', 'teacher', 'student'

class FileUploadCreate(FileUploadBase):
    uploaded_by_id: UUID  # Required when creating

class FileUploadResponse(FileUploadBase):
    id: UUID
    uploaded_by_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class FileDeleteRequest(BaseModel):
    file_ids: List[UUID]

class TargetIDsRequest(BaseModel):
    target_ids: List[UUID]