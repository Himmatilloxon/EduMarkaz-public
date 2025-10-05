from sqlalchemy import Table, ForeignKey, Column
from sqlalchemy.dialects.postgresql import UUID
from shared.database import Base

teacher_center_association = Table(
    "teacher_center_association",
    Base.metadata,
    Column("teacher_id", UUID(as_uuid=True), ForeignKey("edumanage.teachers.id", ondelete="CASCADE"), primary_key=True),
    Column("center_id", UUID(as_uuid=True), ForeignKey("edumanage.education_centers.id", ondelete="CASCADE"), primary_key=True),
    schema="edumanage"
)

student_center_association = Table(
    "student_center_association",
    Base.metadata,
    Column("student_id", UUID(as_uuid=True), ForeignKey("edumanage.students.id", ondelete="CASCADE"), primary_key=True),
    Column("center_id", UUID(as_uuid=True), ForeignKey("edumanage.education_centers.id", ondelete="CASCADE"), primary_key=True),
    schema="edumanage"
)

group_student_association = Table(
    "group_student_association",
    Base.metadata,
    Column("group_id", UUID(as_uuid=True), ForeignKey("edumanage.groups.id", ondelete="CASCADE"), primary_key=True),
    Column("student_id", UUID(as_uuid=True), ForeignKey("edumanage.students.id", ondelete="CASCADE"), primary_key=True),
    schema="edumanage"
)
