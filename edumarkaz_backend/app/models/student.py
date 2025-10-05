import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import DateTime, ForeignKey, Text, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from edumarkaz_backend.app.models.associations import student_center_association, student_parent_association
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shared.app.models.auth.users import User
    from edumarkaz_backend.app.models.parent import Parent
    from edumarkaz_backend.app.models.education_center import EducationCenter


class Student(Base):
    __tablename__ = "students"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("auth_app.users.id", ondelete="CASCADE"),
        primary_key=True,
        default=uuid.uuid4
    )
    name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    surname: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    longitude: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    profile_image: Mapped[str | None] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="students", uselist=False, lazy="raise")

    parents: Mapped[List["Parent"]] = relationship(
        "backend.models.edumarkaz.parent.Parent",
        secondary=student_parent_association,
        back_populates="students",
        lazy="selectin",
    )

    education_centers: Mapped[List["EducationCenter"]] = relationship(
        "backend.models.edumarkaz.education_center.EducationCenter",
        secondary=student_center_association,
        back_populates="students",
        lazy="raise"
    )
