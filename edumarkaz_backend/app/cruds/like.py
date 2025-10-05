from typing import Type, List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from shared.enums import CourseStatus
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.like import Like, LikeTargetType
from shared.app.models.auth.users import User


async def add_like(
    db: AsyncSession,
    user_id: UUID,
    target_id: UUID,
    target_type: LikeTargetType
) -> Like | Type[Like]:
    result = await db.execute(
        select(Like).where(
            Like.user_id == user_id,
            Like.target_id == target_id,
            Like.target_type == target_type
        )
    )
    existing_like = result.scalar_one_or_none()

    if not existing_like:
        like = Like(user_id=user_id, target_id=target_id, target_type=target_type)
        db.add(like)
        await db.commit()
        await db.refresh(like)
        return like
    return existing_like

async def get_like_by_id(
    db: AsyncSession,
    target_id: UUID,
    target_type: LikeTargetType
):
    result = await db.execute(
        select(Like).where(
            Like.target_id == target_id,
            Like.target_type == target_type
        )
    )
    return result.scalar_one_or_none()


async def remove_like(
    db: AsyncSession,
    user_id: UUID,
    target_id: UUID,
    target_type: LikeTargetType
) -> bool:
    result = await db.execute(
        select(Like).where(
            Like.user_id == user_id,
            Like.target_id == target_id,
            Like.target_type == target_type
        )
    )
    like = result.scalar_one_or_none()

    if like:
        await db.delete(like)
        await db.commit()
        return True
    return False


async def get_like_count(
    db: AsyncSession,
    target_id: UUID,
    target_type: LikeTargetType
) -> int:
    result = await db.execute(
        select(Like).where(
            Like.target_id == target_id,
            Like.target_type == target_type
        )
    )
    return len(result.scalars().all())


async def is_liked_by_user(
    db: AsyncSession,
    user_id: UUID,
    target_id: UUID,
    target_type: LikeTargetType
) -> bool:
    result = await db.execute(
        select(Like).where(
            Like.user_id == user_id,
            Like.target_id == target_id,
            Like.target_type == target_type
        )
    )
    return result.scalar_one_or_none() is not None


async def get_liked_items_by_user(db: AsyncSession, user_id: UUID):
    result = await db.execute(
        select(Like).where(Like.user_id == user_id)
    )
    return result.scalars().all()


async def get_liked_courses_by_user(
    db: AsyncSession,
    user_id: UUID,
    skip: int = 0,
    limit: int = 10
) -> List[Course]:
    # Step 1: Get most recently liked course IDs (with pagination here)
    subquery = (
        select(Like.target_id)
        .where(
            Like.user_id == user_id,
            Like.target_type == LikeTargetType.course
        )
        .order_by(Like.created_at.desc())
        .offset(skip)
        .limit(limit)
        .subquery()
    )

    # Step 2: Load full course info with joins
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
