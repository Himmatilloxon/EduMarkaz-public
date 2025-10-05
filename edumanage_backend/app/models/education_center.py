import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import String, Text, Integer, DateTime, Enum, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import UzbRegions

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumanage_backend.app.models.teacher import Teacher
    from edumanage_backend.app.models.student import Student


class EducationCenter(Base):
    __tablename__ = "education_centers"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), primary_key=True, default=uuid.uuid4)
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    latitude: Mapped[str | None] = mapped_column(String, nullable=True)
    longitude: Mapped[str | None] = mapped_column(String, nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    instagram: Mapped[str | None] = mapped_column(String(255), nullable=True)
    telegram: Mapped[str | None] = mapped_column(String(255), nullable=True)
    region: Mapped[UzbRegions] = mapped_column(Enum(UzbRegions), default=UzbRegions.unknown)

    radius: Mapped[int | None] = mapped_column(Integer, nullable=True)

    profile_image: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship(
        "backend.models.auth.users.User",  # fully qualified
        back_populates="edumanage_education_centers",
        uselist=False,
        lazy="raise",
    )
    teachers: Mapped[List["Teacher"]] = relationship(
        "backend.models.edumanage.teacher.Teacher",  # fully qualified
        secondary="edumanage.teacher_center_association",
        back_populates="education_centers",
        lazy="raise",
    )
    students: Mapped[List["Student"]] = relationship(
        "backend.models.edumanage.student.Student",  # fully qualified
        secondary="edumanage.student_center_association",
        back_populates="education_centers",
        lazy="raise",
    )

