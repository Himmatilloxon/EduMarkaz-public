import uuid
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, DateTime, ForeignKey, Enum, func

from shared.database import Base
from shared.enums import FileTargetType
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from shared.app.models.auth.users import User

class FileUpload(Base):
    __tablename__ = "file_uploads"
    __table_args__ = {"schema": "edumarkaz"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename: Mapped[str] = mapped_column(String, nullable=False)
    path: Mapped[str | None] = mapped_column(String, nullable=True)
    type: Mapped[str | None] = mapped_column(String, nullable=True)  # e.g., image, pdf, docx

    uploaded_by_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("auth_app.users.id", ondelete="CASCADE"), nullable=False
    )

    target_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    target_type: Mapped[FileTargetType | None] = mapped_column(
        Enum(FileTargetType, name="filetargettype"), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    uploaded_by: Mapped["User"] = relationship("backend.models.auth.users.User", back_populates="files", lazy="raise")
