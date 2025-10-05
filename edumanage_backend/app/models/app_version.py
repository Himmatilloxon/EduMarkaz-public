import uuid
from datetime import datetime

from sqlalchemy import String, DateTime, Boolean, Enum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.database import Base
from shared.enums import PlatformType


class AppVersion(Base):
    __tablename__ = "app_versions"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    platform: Mapped[PlatformType] = mapped_column(Enum(PlatformType, name='platformtype'), nullable=False)
    version: Mapped[str] = mapped_column(String, nullable=False)
    force_update: Mapped[bool] = mapped_column(Boolean, default=False)
    store_link: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
