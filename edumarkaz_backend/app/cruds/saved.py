from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from sqlalchemy.orm import joinedload, selectinload

from shared.enums import CourseStatus
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.saved import Saved
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.saved import SavedTargetType


async def save_item(db: AsyncSession, user_id: UUID, target_id: UUID, target_type: SavedTargetType) -> Saved:
    new_save = Saved(
        user_id=user_id,
        target_id=target_id,
        target_type=target_type,
    )
    db.add(new_save)
    await db.commit()
    await db.refresh(new_save)
    return new_save


async def unsave_item(db: AsyncSession, user_id: UUID, target_id: UUID, target_type: SavedTargetType) -> bool:
    stmt = select(Saved).filter_by(
        user_id=user_id,
        target_id=target_id,
        target_type=target_type
    )
    result = await db.execute(stmt)
    saved = result.scalar_one_or_none()
    if saved:
        await db.delete(saved)
        await db.commit()
        return True
    return False

async def get_saved_by_id(db: AsyncSession, target_id: UUID) -> Saved:
    stmt = select(Saved).filter_by(target_id=target_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_saved_items_by_user(db: AsyncSession, user_id: UUID) -> List[Saved]:
    stmt = select(Saved).filter_by(user_id=user_id)
    result = await db.execute(stmt)
    return result.scalars().all()


async def is_item_saved(db: AsyncSession, user_id: UUID, target_id: UUID, target_type: SavedTargetType) -> bool:
    stmt = select(Saved).filter_by(
        user_id=user_id,
        target_id=target_id,
        target_type=target_type
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None


async def get_saved_count(db: AsyncSession, target_id: UUID, target_type: SavedTargetType) -> int:
    stmt = select(Saved).filter_by(
        target_id=target_id,
        target_type=target_type
    )
    result = await db.execute(stmt)
    return len(result.scalars().all())


async def get_saved_courses_by_user(
    db: AsyncSession,
    user_id: UUID,
    skip: int = 0,
    limit: int = 10
) -> List[Course]:
    # Step 1: Get most recent saved course IDs (with pagination at Saved level)
    subquery = (
        select(Saved.target_id)
        .where(
            Saved.user_id == user_id,
            Saved.target_type == SavedTargetType.course
        )
        .order_by(Saved.created_at.desc())
        .offset(skip)
        .limit(limit)
        .subquery()
    )

    # Step 2: Load full Course info with joins
    result = await db.execute(
        select(Course)
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .where(Course.id.in_(select(subquery.c.target_id)))
        .where(Course.status != CourseStatus.deleted)
    )

    return result.scalars().all()
