from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Optional

from shared.enums import EnrollmentStatus
from edumarkaz_backend.app.models.course_enrollment import CourseEnrollment
from edumarkaz_backend.app.schemas.course import ShortCourseOut
from shared.app.schemas.auth.users import UserShortResponse


class CourseEnrollmentBase(BaseModel):
    course_id: UUID
    price: float
    discount: Optional[float] = 0.0
    duration: Optional[str] = None


class CourseEnrollmentCreate(CourseEnrollmentBase):
    pass


class CourseEnrollmentResponse(CourseEnrollmentBase):
    id: UUID
    user: UserShortResponse
    applied_at: datetime
    status: EnrollmentStatus
    payment_id: Optional[UUID]
    course: ShortCourseOut

    @classmethod
    def from_orm_custom(cls, enr: CourseEnrollment) -> "CourseEnrollmentResponse":
        assert enr.course.grade_type_assocs is not None, "Missing grade_type_assocs"
        assert enr.course.schedule_assocs is not None, "Missing schedule_assocs"

        return cls(
            id=enr.id,
            user=UserShortResponse.model_validate(enr.user),
            applied_at=enr.applied_at,
            status=enr.status,
            payment_id=enr.payment_id,
            course=ShortCourseOut.from_orm_custom(enr.course),
            course_id=enr.course.id,
            price=enr.price,
            discount=enr.discount,
            duration=enr.duration
        )

    model_config = ConfigDict(from_attributes=True)

class CourseEnrollmentStatusUpdate(BaseModel):
    status: EnrollmentStatus

class CourseEnrollmentUpdate(BaseModel):
    price: Optional[float] = None
    discount: Optional[float] = None
    duration: Optional[str] = None
    payment_id: Optional[UUID] = None
    status: Optional[EnrollmentStatus] = None
