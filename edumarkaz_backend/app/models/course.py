import uuid
from datetime import datetime
from typing import List, TYPE_CHECKING

from sqlalchemy import String, Float, ForeignKey, Text, Enum, DateTime, func, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import CourseStatus, CourseCategoryType, UzbRegions
from edumarkaz_backend.app.models.associations import course_teacher_association

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumarkaz_backend.app.models.teacher import Teacher
    from edumarkaz_backend.app.models.associations import CourseGradeTypeAssociation, CourseWeekdayAssociation
    from edumarkaz_backend.app.models.course_enrollment import CourseEnrollment


class Course(Base):
    __tablename__ = "courses"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category_type: Mapped[CourseCategoryType] = mapped_column(Enum(CourseCategoryType, name="coursecategorytype"), default=CourseCategoryType.all)
    price: Mapped[int] = mapped_column(Integer, default=0)
    discount: Mapped[int] = mapped_column(Integer, default=0)
    duration: Mapped[str | None] = mapped_column(String, nullable=True)
    region: Mapped[UzbRegions] = mapped_column(Enum(UzbRegions, name="uzbregions"), default=UzbRegions.unknown)
    latitude: Mapped[str | None] = mapped_column(String, nullable=True)
    longitude: Mapped[str | None] = mapped_column(String, nullable=True)
    youtube_url: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[CourseStatus] = mapped_column(Enum(CourseStatus, name="coursestatus"), default=CourseStatus.active)

    view_count: Mapped[int] = mapped_column(Integer, default=0)
    average_rating: Mapped[float] = mapped_column(Float, default=0.0)
    share_count: Mapped[int] = mapped_column(Integer, default=0)

    creator_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    # Relationships
    teachers: Mapped[List["Teacher"]] = relationship("backend.models.edumarkaz.teacher.Teacher", secondary=course_teacher_association, back_populates="courses", lazy="raise")
    creator: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="courses", lazy="raise")

    grade_type_assocs: Mapped[List["CourseGradeTypeAssociation"]] = relationship("backend.models.edumarkaz.associations.CourseGradeTypeAssociation", back_populates="course", cascade="all, delete-orphan", lazy="raise")
    schedule_assocs: Mapped[List["CourseWeekdayAssociation"]] = relationship("backend.models.edumarkaz.associations.CourseWeekdayAssociation", back_populates="course", cascade="all, delete-orphan", lazy="raise")
    enrollments: Mapped[List["CourseEnrollment"]] = relationship("backend.models.edumarkaz.course_enrollment.CourseEnrollment", back_populates="course", cascade="all, delete-orphan", lazy="raise")
