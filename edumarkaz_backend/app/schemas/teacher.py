import uuid
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from shared.enums import CourseCategoryType
from shared.app.schemas.auth.users import UserShortResponse, UserOutwithImage


class TeacherBase(BaseModel):
    name: Optional[str]
    surname: Optional[str]
    specialization: CourseCategoryType = CourseCategoryType.undefined
    experience: Optional[int] = Field(default=0, ge=0)
    bio: Optional[str]
    average_rating: Optional[float] = Field(default=0.0, ge=0.0, le=5.0)
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    profile_image: Optional[str] = None


class TeacherCreate(TeacherBase):
    education_center_ids: Optional[List[uuid.UUID]] = None


class TeacherUpdate(TeacherBase):
    center_ids: Optional[List[uuid.UUID]] = None


class TeacherResponse(TeacherBase):
    id: uuid.UUID
    education_center_ids: Optional[List[uuid.UUID]] = None
    user: Optional[UserShortResponse] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeacherShortResponse(BaseModel):
    id: uuid.UUID
    name: Optional[str]
    surname: Optional[str]
    specialization: Optional[str]
    profile_image: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class TeacherWithImage(BaseModel):
    id: uuid.UUID
    name: Optional[str]
    surname: Optional[str]
    average_rating: Optional[float]
    user: Optional[UserOutwithImage]

    model_config = ConfigDict(from_attributes=True)

class CourseTeacherListResponse(BaseModel):
    course_id: uuid.UUID
    teachers: list[TeacherWithImage]