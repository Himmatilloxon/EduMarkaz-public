from typing import Optional, cast, List
from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from edumarkaz_backend.app.cruds.file import delete_file
from shared.enums import CourseCategoryType, LikeTargetType, SavedTargetType, ReviewTargetType
from edumarkaz_backend.app.models.education_center import EducationCenter
from edumarkaz_backend.app.models.like import Like
from edumarkaz_backend.app.models.review import Review
from edumarkaz_backend.app.models.saved import Saved
from edumarkaz_backend.app.models.teacher import Teacher
from shared.app.cruds.utils.create_user import create_user
from edumarkaz_backend.app.schemas.teacher import TeacherCreate, TeacherUpdate
from shared.utils.file_id_extractor import extract_file_id


async def create_teacher(db: AsyncSession, teacher_data: TeacherCreate):
    return await create_user(db, Teacher, teacher_data)


async def get_teacher(db: AsyncSession, teacher_id: UUID):
    result = await db.execute(
        select(Teacher)
        .options(
            selectinload(Teacher.user),
            selectinload(Teacher.education_centers)
        )
        .filter(Teacher.id == teacher_id)
    )
    return result.scalar_one_or_none()


async def update_teacher(db: AsyncSession, teacher_id: UUID, updates: TeacherUpdate):
    result = await db.execute(select(Teacher).filter(Teacher.id == teacher_id))
    db_teacher = result.scalar_one_or_none()
    if not db_teacher:
        return None

    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(db_teacher, field, value)

    await db.commit()
    await db.refresh(db_teacher)
    return db_teacher


async def delete_teacher(db: AsyncSession, teacher_id: UUID):
    # 1. Fetch teacher
    result = await db.execute(select(Teacher).filter(Teacher.id == teacher_id))
    teacher = result.scalar_one_or_none()
    if not teacher:
        return None

    # 2. Delete teacher's profile image (if present)
    if teacher.profile_image:
        file_id = extract_file_id(teacher.profile_image)
        await delete_file(db, file_id)

    # 3. Remove likes, saves, and reviews where teacher is target
    await db.execute(
        delete(Like).where(
            (Like.target_id == teacher_id) &
            (Like.target_type == LikeTargetType.teacher)
        )
    )
    await db.execute(
        delete(Saved).where(
            (Saved.target_id == teacher_id) &
            (Saved.target_type == SavedTargetType.teacher)
        )
    )
    await db.execute(
        delete(Review).where(
            (Review.reviewed_id == teacher_id) &
            (Review.reviewed_type == ReviewTargetType.teacher)
        )
    )

    # 4. Delete teacher record (cascades to associations)
    await db.delete(teacher)

    # 5. Commit all changes
    await db.commit()

    return teacher


async def get_all_teachers(
    db: AsyncSession,
    search: Optional[str] = None,
    specialization: CourseCategoryType = CourseCategoryType.all,
    min_experience: Optional[int] = None,
    min_rating: Optional[float] = None,
    limit: int = 10,
    skip: int = 0,
) -> list[Teacher]:
    stmt = select(Teacher).options(selectinload(Teacher.user))

    if search:
        stmt = stmt.filter(
            Teacher.name.ilike(f"%{search}%") |
            Teacher.surname.ilike(f"%{search}%") |
            Teacher.bio.ilike(f"%{search}%")
        )

    if specialization != CourseCategoryType.all:
        stmt = stmt.filter(Teacher.specialization.ilike(f"%{specialization}%"))

    if min_experience is not None:
        stmt = stmt.filter(Teacher.experience >= min_experience)

    if min_rating is not None:
        stmt = stmt.filter(Teacher.average_rating >= min_rating)

    stmt = stmt.offset(skip).limit(limit)

    result = await db.execute(stmt)
    return result.scalars().all()


async def link_teacher_to_center(db: AsyncSession, teacher_id: UUID, center_id: UUID):
    teacher_result = await db.execute(select(Teacher).filter(Teacher.id == teacher_id))
    teacher = teacher_result.scalar_one_or_none()

    center_result = await db.execute(select(EducationCenter).filter(EducationCenter.id == center_id))
    center = center_result.scalar_one_or_none()

    if not teacher or not center:
        return False

    teacher_centers = cast(List[EducationCenter], teacher.education_centers)

    if center in teacher_centers:
        return False

    teacher_centers.append(center)
    await db.commit()
    return True


async def get_teacher_centers(db: AsyncSession, teacher_id: UUID) -> list[EducationCenter]:
    teacher = await get_teacher(db, teacher_id)
    if not teacher:
        return []
    return teacher.education_centers


async def unlink_center_from_teacher(db: AsyncSession, teacher_id: UUID, center_id: UUID) -> bool:
    teacher = await get_teacher(db, teacher_id)
    result = await db.execute(select(EducationCenter).filter(EducationCenter.id == center_id))
    center = result.scalar_one_or_none()

    if not teacher or not center or center not in teacher.education_centers:
        return False

    teacher_centers = cast(List[EducationCenter], teacher.education_centers)

    teacher_centers.remove(center)
    await db.commit()
    return True
