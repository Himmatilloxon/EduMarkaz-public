from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from edumarkaz_backend.app.models.follow import Follow


async def create_follow(db: AsyncSession, follower_id: UUID, followed_id: UUID):
    exists = await db.execute(select(Follow).where(
        Follow.follower_id == follower_id,
        Follow.followed_id == followed_id
    ))
    exists = exists.scalar_one_or_none()

    if exists:
        return None  # Already followed

    new_follow = Follow(follower_id=follower_id, followed_id=followed_id)
    db.add(new_follow)
    try:
        await db.commit()
        await db.refresh(new_follow)
        return new_follow
    except IntegrityError:
        await db.rollback()
        return None


async def get_user_follows(db: AsyncSession, follower_id: UUID):
    follow = await db.execute(select(Follow).where(Follow.follower_id == follower_id))
    return follow.scalar_one_or_none()


async def get_follow_by_id(db: AsyncSession, follow_id: UUID):
    follow = await db.execute(select(Follow).where(Follow.id == follow_id))
    return follow.scalar_one_or_none()


async def delete_follow(db: AsyncSession, follower_id: UUID, follow_id: UUID):
    follow = await get_follow_by_id(db, follow_id)
    if follow and follow.follower_id == follower_id:
        await db.delete(follow)
        await db.commit()
        return True
    return False


async def delete_follow_by_center(db: AsyncSession, follower_id: UUID, followed_id: UUID):
    follow = await db.execute(select(Follow).where(
        Follow.follower_id == follower_id,
        Follow.followed_id == followed_id
    ))
    follow = follow.scalar_one_or_none()
    if follow:
        await db.delete(follow)
        await db.commit()
        return True
    return False


async def get_all_follows(db: AsyncSession, skip: int = 0, limit: int = 10):
    follows = await db.execute(select(Follow).offset(skip).limit(limit))
    return follows.scalars().all()


async def count_user_follows(db: AsyncSession, user_id: UUID) -> int:
    result = await db.execute(
        select(func.count()).where(Follow.follower_id == user_id)
    )
    return result.scalar_one()


async def count_followers_of_user(db: AsyncSession, user_id: UUID) -> int:
    result = await db.execute(
        select(func.count()).where(Follow.followed_id == user_id)
    )
    return result.scalar_one()


async def is_followed_by_user(db: AsyncSession, user_id: UUID, target_id: UUID) -> bool:
    result = await db.execute(
        select(Follow).where(
            Follow.follower_id == user_id,
            Follow.followed_id == target_id
        )
    )
    return result.scalar_one_or_none() is not None
