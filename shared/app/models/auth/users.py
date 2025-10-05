import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, Enum, func, Boolean
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.database import Base
from shared.enums import UserType, UserStatus


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "auth_app"}

    id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    phone_number: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=True)
    password: Mapped[str] = mapped_column(String, nullable=False)

    user_type: Mapped[UserType] = mapped_column(Enum(UserType, name="usertype"), nullable=False)
    user_status: Mapped[UserStatus] = mapped_column(Enum(UserStatus, name="userstatus"), nullable=False, default=UserStatus.active)
    is_local: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

