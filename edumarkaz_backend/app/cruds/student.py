import uuid
from typing import List, Optional, cast

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_
from sqlalchemy.orm import selectinload

from edumarkaz_backend.app.cruds.file import delete_file
from edumarkaz_backend.app.cruds.utils.shared import get_parent_by_id, get_student_by_id
from edumarkaz_backend.app.models.student import Student
from edumarkaz_backend.app.models.parent import Parent
from edumarkaz_backend.app.schemas.student import StudentCreate, StudentUpdate
from shared.app.cruds.utils.create_user import create_user
from shared.utils.file_id_extractor import extract_file_id


async def create_student(student_data: StudentCreate, db: AsyncSession):
    return await create_user(db, Student, student_data)


async def update_student(db: AsyncSession, student_id: uuid.UUID, student_data: StudentUpdate):
    return await get_student_by_id(db, student_id)  # Simply return the student, no updates applied here


async def delete_student(db: AsyncSession, student_id: uuid.UUID):
    student = await get_student_by_id(db, student_id)

    if student.profile_image:
        file_id = extract_file_id(str(student.profile_image))
        await delete_file(db, file_id)

    await db.delete(student)
    await db.commit()


async def get_all_students(
    db: AsyncSession,
    search: Optional[str] = None,
    center_id: Optional[uuid.UUID] = None,
    teacher_id: Optional[uuid.UUID] = None,
    limit: int = 10,
    offset: int = 0,
) -> List[Student]:
    stmt = select(Student).options(selectinload(Student.user))

    if search:
        stmt = stmt.filter(
            or_(
                Student.name.ilike(f"%{search}%"),
                Student.surname.ilike(f"%{search}%"),
            )
        )
    if center_id:
        stmt = stmt.filter(Student.education_centers.any(id=center_id))
    # if teacher_id:
        # stmt = stmt.filter(Student.teachers.any(id=teacher_id))

    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_student_parents(db: AsyncSession, student_id: uuid.UUID) -> List[Parent]:
    student = await get_student_by_id(db, student_id)
    if not student:
        return []
    await db.refresh(student)  # Ensure relationships are loaded
    return student.parents


async def link_parent_to_student(db: AsyncSession, student_id: uuid.UUID, parent_id: uuid.UUID) -> bool:
    student = await get_student_by_id(db, student_id)
    parent = await get_parent_by_id(db, parent_id)

    if not student or not parent:
        return False

    await db.refresh(student)

    student_parents = cast(List[Parent], student.parents)

    if parent in student_parents:
        return False  # Already linked

    student_parents.append(parent)
    await db.commit()
    return True


async def unlink_parent_from_student(db: AsyncSession, student_id: uuid.UUID, parent_id: uuid.UUID) -> bool:
    student = await get_student_by_id(db, student_id)
    parent = await get_parent_by_id(db, parent_id)

    if not student or not parent:
        return False

    await db.refresh(student)

    student_parents = cast(List[Parent], student.parents)

    if parent not in student_parents:
        return False

    student_parents.remove(parent)
    await db.commit()
    return True
