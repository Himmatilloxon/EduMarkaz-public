import uuid
from datetime import datetime
from sqlalchemy import ForeignKey, String, Text, DateTime, Enum, Integer, Boolean, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shared.database import Base
from shared.enums import SubmissionStatus


class TaskSubmission(Base):
    __tablename__ = "task_submissions"
    __table_args__ = {"schema": "edumanage"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    task_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.tasks.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("edumanage.students.id", ondelete="CASCADE"), nullable=False
    )

    # Submission data
    submission_link: Mapped[str | None] = mapped_column(String, nullable=True)  # file or URL
    answer_text: Mapped[str | None] = mapped_column(Text, nullable=True)        # optional written answer
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())

    # Grading
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Metadata
    status: Mapped[SubmissionStatus] = mapped_column(
        Enum(SubmissionStatus, name="submissionstatus"), default=SubmissionStatus.submitted, nullable=False
    )
    is_latest: Mapped[bool] = mapped_column(Boolean, default=True)  # useful if resubmissions allowed

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now())

    # Relationships
    task = relationship("backend.models.edumanage.task.Task", back_populates="submissions")
    student = relationship("backend.models.edumanage.student.Student", back_populates="submissions")
