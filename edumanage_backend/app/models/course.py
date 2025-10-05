import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import String, ForeignKey, Text, Enum, DateTime, func, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import CourseStatus, CourseCategoryType, UzbRegions

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumanage_backend.app.models.teacher import Teacher
    from edumanage_backend.app.models.group import Group
    from edumanage_backend.app.models.task import Task
    from edumanage_backend.app.models.session import Session


class Course(Base):
    __tablename__ = "courses"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
  
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category_type: Mapped[CourseCategoryType] = mapped_column(Enum(CourseCategoryType, name="coursecategorytype"), default=CourseCategoryType.all)
  
    price: Mapped[int] = mapped_column(Integer, default=0)
    discount: Mapped[int] = mapped_column(Integer, default=0)
  
    duration: Mapped[str | None] = mapped_column(String, nullable=True)
    start_date: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
    end_date: Mapped[str | None] = mapped_column(DateTime(timezone=True), nullable=True)
  
    region: Mapped[UzbRegions] = mapped_column(Enum(UzbRegions, name="uzbregions"), default=UzbRegions.unknown)
    latitude: Mapped[str | None] = mapped_column(String, nullable=True)
    longitude: Mapped[str | None] = mapped_column(String, nullable=True)
    youtube_url: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[CourseStatus] = mapped_column(Enum(CourseStatus, name="coursestatus"), default=CourseStatus.active)

    creator_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False)
    teacher_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("edumanage.teachers.id", ondelete="CASCADE"), nullable=False)
  
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    # Relationships
    teacher: Mapped["Teacher"] = relationship("backend.models.edumanage.teacher.Teacher", back_populates="courses", lazy="raise")
    creator: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="edumanage_courses", lazy="raise")
    groups: Mapped[List["Group"]] = relationship("backend.models.edumanage.group.Group", back_populates="course", cascade="all, delete-orphan", lazy="raise")
    tasks: Mapped[List["Task"]] = relationship("backend.models.edumanage.task.Task", back_populates="course", cascade="all, delete-orphan", lazy="raise")
    sessions: Mapped[List["Session"]] = relationship("backend.models.edumanage.session.Session", back_populates="course", cascade="all, delete-orphan", lazy="raise")
