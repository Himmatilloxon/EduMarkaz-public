import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Table, ForeignKey, Enum, Column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from shared.database import Base
from shared.enums import CourseGradeType, WeekDays

if TYPE_CHECKING:
    from edumarkaz_backend.app.models.course import Course

# Many-to-Many association tables (still declared with Table)
student_center_association = Table(
    "student_center_association",
    Base.metadata,
    Column("student_id", UUID(as_uuid=True), ForeignKey("edumarkaz.students.id", ondelete="CASCADE"), primary_key=True),
    Column("center_id", UUID(as_uuid=True), ForeignKey("edumarkaz.education_centers.id", ondelete="CASCADE"), primary_key=True),
    schema="edumarkaz"
)

teacher_center_association = Table(
    "teacher_center_association",
    Base.metadata,
    Column("teacher_id", UUID(as_uuid=True), ForeignKey("edumarkaz.teachers.id", ondelete="CASCADE"), primary_key=True),
    Column("center_id", UUID(as_uuid=True), ForeignKey("edumarkaz.education_centers.id", ondelete="CASCADE"), primary_key=True),
    schema="edumarkaz"
)

student_parent_association = Table(
    "student_parent_association",
    Base.metadata,
    Column("student_id", UUID(as_uuid=True), ForeignKey("edumarkaz.students.id", ondelete="CASCADE"), primary_key=True),
    Column("parent_id", UUID(as_uuid=True), ForeignKey("edumarkaz.parents.id", ondelete="CASCADE"), primary_key=True),
    schema="edumarkaz"
)

course_teacher_association = Table(
    "course_teacher_association",
    Base.metadata,
    Column("course_id", UUID(as_uuid=True), ForeignKey("edumarkaz.courses.id", ondelete="CASCADE"), primary_key=True),
    Column("teacher_id", UUID(as_uuid=True), ForeignKey("edumarkaz.teachers.id", ondelete="CASCADE"), primary_key=True),
    schema="edumarkaz"
)


class CourseGradeTypeAssociation(Base):
    __tablename__ = "course_grade_types"
    __table_args__ = {"schema": "edumarkaz"}

    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("edumarkaz.courses.id", ondelete="CASCADE"), primary_key=True)
    grade_type: Mapped[CourseGradeType] = mapped_column(Enum(CourseGradeType, name="coursegradetype"), primary_key=True)

    course: Mapped["Course"] = relationship("backend.models.edumarkaz.course.Course", back_populates="grade_type_assocs", lazy="raise")


class CourseWeekdayAssociation(Base):
    __tablename__ = "course_weekdays"
    __table_args__ = {"schema": "edumarkaz"}

    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("edumarkaz.courses.id", ondelete="CASCADE"), primary_key=True)
    weekday: Mapped[WeekDays] = mapped_column(Enum(WeekDays, name="weekdays"), primary_key=True)

    course: Mapped["Course"] = relationship("backend.models.edumarkaz.course.Course", back_populates="schedule_assocs", lazy="raise")
