from uuid import UUID
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, ConfigDict, field_validator

from shared.enums import CourseStatus, CourseCategoryType, CourseGradeType, UzbRegions, WeekDays, CenterBillingMode
from edumarkaz_backend.app.models.course import Course
from shared.app.schemas.auth.users import UserShortResponse


class BaseCourse(BaseModel):
    title: str
    description: Optional[str] = None
    category_type: Optional[CourseCategoryType] = CourseCategoryType.all
    grade_type: List[CourseGradeType] = []
    price: Optional[int] = 0
    discount: Optional[int] = 0
    duration: Optional[str] = None
    schedule: List[WeekDays] = []
    region: Optional[UzbRegions] = UzbRegions.unknown
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    youtube_url: Optional[str] = None
    status: Optional[CourseStatus] = CourseStatus.active

    model_config = ConfigDict(from_attributes=True)

    @field_validator("grade_type", mode="before")
    @classmethod
    def convert_grade_types(cls, value):
        if not value:
            return []
        if isinstance(value, (str, int, CourseGradeType)):
            value = [value]

        result = []
        for item in value:
            if isinstance(item, int):
                item = f"{item:02d}"
            if isinstance(item, str):
                try:
                    result.append(CourseGradeType(item))
                    continue
                except ValueError:
                    raise ValueError(f"Invalid grade type string: {item}")
            elif isinstance(item, CourseGradeType):
                result.append(item)
            else:
                raise ValueError(f"Unsupported grade type value: {item}")
        return result

class CourseCreate(BaseCourse):
    title: str  # Required for creation


class CourseUpdate(BaseCourse):
    title: Optional[str] = None
    # All fields remain optional (inherit from BaseCourse)


class CourseOut(BaseCourse):
    """
    Custom schema that requires conversion via from_orm_custom(), not FastAPI's default from_orm().
    """

    id: UUID
    grade_type: List[str]
    schedule: List[str]
    price: int
    discount: int
    view_count: int
    average_rating: float
    region: Optional[UzbRegions] = UzbRegions.unknown
    creator: Optional[UserShortResponse]
    billing_mode: Optional[CenterBillingMode] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)

    @classmethod
    def from_orm_custom(cls, course: Course) -> "CourseOut":
        return cls(
            id=course.id,
            title=course.title,
            description=course.description,
            category_type=course.category_type,
            grade_type=[assoc.grade_type.value for assoc in course.grade_type_assocs],
            schedule=[assoc.weekday.value for assoc in course.schedule_assocs],
            price=course.price,
            discount=course.discount,
            duration=course.duration,
            youtube_url=course.youtube_url,
            view_count=course.view_count,
            average_rating=course.average_rating,
            region=course.region,
            creator=UserShortResponse.model_validate(course.creator) if course.creator else None,
            billing_mode=course.creator.education_centers.billing_mode
            if course.creator and course.creator.education_centers else None,
            created_at=course.created_at,
        )


class ShortCourseOut(BaseModel):
    """
    Custom schema that requires conversion via from_orm_custom(), not FastAPI's default from_orm().
    """

    id: UUID
    title: str
    category_type: CourseCategoryType
    grade_type: List[str]
    schedule: List[str]
    price: int
    discount: int
    region: UzbRegions
    creator: Optional[UserShortResponse]
    view_count: int
    average_rating: float

    model_config = ConfigDict(from_attributes=True, use_enum_values=True)

    @classmethod
    def from_orm_custom(cls, course: Course) -> "ShortCourseOut":
        return cls(
            id=course.id,
            title=course.title,
            category_type=course.category_type,
            grade_type=[assoc.grade_type.value for assoc in course.grade_type_assocs],
            schedule=[assoc.weekday.value for assoc in course.schedule_assocs],
            price=course.price,
            discount=course.discount,
            view_count=course.view_count,
            average_rating=course.average_rating,
            region=course.region,
            creator=UserShortResponse.model_validate(course.creator) if course.creator else None,
        )


class CourseStatUpdate(BaseModel):
    course_id: UUID
    views: Optional[int] = 0
    shares: Optional[int] = 0


class BatchCourseStatsUpdate(BaseModel):
    updates: List[CourseStatUpdate]

class CourseTeacherUpdate(BaseModel):
    teacher_ids: List[UUID]

class CourseTeacherResponse(BaseModel):
    course_id: UUID
    teacher_ids: List[UUID]

class CourseTeacherRemove(BaseModel):
    teacher_ids: List[UUID]