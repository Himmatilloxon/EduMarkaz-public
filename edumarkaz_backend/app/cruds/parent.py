from typing import Type, List, Optional, cast

from sqlalchemy import func, select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from edumarkaz_backend.app.cruds.file import delete_file
from edumarkaz_backend.app.cruds.utils.shared import get_student_by_id
from edumarkaz_backend.app.cruds.utils.shared import get_parent_by_id
from edumarkaz_backend.app.models.parent import Parent
from edumarkaz_backend.app.models.student import Student
from edumarkaz_backend.app.schemas.parent import ParentCreate, ParentUpdate
from shared.app.cruds.utils.create_user import create_user
from uuid import UUID

from shared.utils.file_id_extractor import extract_file_id


async def create_parent(db: AsyncSession, parent_data: ParentCreate) -> Parent:
    return await create_user(db, Parent, parent_data)


async def update_parent(db: AsyncSession, parent_id: UUID, parent_data: ParentUpdate) -> Type[Parent] | None:
    parent = await get_parent_by_id(db, parent_id)
    if not parent:
        return None

    for key, value in parent_data.model_dump(exclude_unset=True).items():
        setattr(parent, key, value)

    parent.updated_at = func.now()
    await db.commit()
    await db.refresh(parent)
    return parent


async def delete_parent(db: AsyncSession, parent_id: UUID) -> bool:
    parent = await get_parent_by_id(db, parent_id)
    if not parent:
        return False

    if parent.profile_image:
        file_id = extract_file_id(parent.profile_image)
        await delete_file(db, file_id)

    await db.delete(parent)
    await db.commit()
    return True


async def get_all_parents(
    db: AsyncSession,
    search: Optional[str] = None,
    limit: int = 10,
    offset: int = 0
) -> List[Parent]:
    stmt = select(Parent).options(selectinload(Parent.user))

    if search:
        stmt = stmt.where(
            or_(
                Parent.name.ilike(f"%{search}%"),
                Parent.surname.ilike(f"%{search}%")
            )
        )

    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_parent_students(db: AsyncSession, parent_id: UUID) -> List[Student]:
    parent = await get_parent_by_id(db, parent_id)
    if not parent:
        return []
    return parent.students


async def link_student_to_parent(db: AsyncSession, parent_id: UUID, student_id: UUID) -> bool:
    parent = await get_parent_by_id(db, parent_id)
    student = await get_student_by_id(db, student_id)

    if not parent or not student:
        return False

    parent_students = cast(List[Student], parent.students)

    if student in parent_students:
        return False  # Already linked

    parent_students.append(student)
    await db.commit()
    return True


async def unlink_student_from_parent(db: AsyncSession, parent_id: UUID, student_id: UUID) -> bool:
    parent = await get_parent_by_id(db, parent_id)
    student = await get_student_by_id(db, student_id)

    if not parent or not student or student not in parent.students:
        return False

    parent_students = cast(List[Student], parent.students)

    parent_students.remove(student)
    await db.commit()
    return True
