import logging
import uuid
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from edumarkaz_backend.app.cruds.file import delete_files_by_target
from shared.enums import FileTargetType, AchievementStatus
from edumarkaz_backend.app.models.achievement import Achievement
from edumarkaz_backend.app.schemas.achievement import AchievementCreate, AchievementUpdate

logger = logging.getLogger(__name__)


async def create_achievement(db: AsyncSession, achievement_data: AchievementCreate) -> Achievement | None:
    logger.info(f"[CREATE_ACHIEVEMENT] Creating achievement for user {achievement_data.user_id}")
    achievement = Achievement(**achievement_data.model_dump())

    db.add(achievement)
    await db.commit()
    await db.refresh(achievement)

    logger.info(f"[CREATE_ACHIEVEMENT] Created achievement {achievement.id} for user {achievement.user_id}")
    return await get_achievement_by_id(db, achievement.id)


async def update_achievement(db: AsyncSession, achievement: Achievement, achievement_data: AchievementUpdate):
    logger.info(f"[UPDATE_ACHIEVEMENT] Updating achievement {achievement.id}")
    for key, value in achievement_data.model_dump(exclude_unset=True).items():
        setattr(achievement, key, value)
    achievement.updated_at = func.now()

    await db.commit()
    await db.refresh(achievement)
    logger.info(f"[UPDATE_ACHIEVEMENT] Updated achievement {achievement.id}")
    return await get_achievement_by_id(db, achievement.id)


async def delete_achievement(db: AsyncSession, achievement: Achievement):
    logger.info(f"[DELETE_ACHIEVEMENT] Deleting achievement {achievement.id}")

    await delete_files_by_target(db, achievement.id, FileTargetType.achievement)
    logger.info(f"[DELETE_ACHIEVEMENT] Related files deleted for achievement {achievement.id}")

    await db.delete(achievement)
    await db.commit()

    logger.info(f"[DELETE_ACHIEVEMENT] Achievement {achievement.id} deleted")
    return True


async def get_achievement_by_id(db: AsyncSession, achievement_id: uuid.UUID):
    logger.info(f"[GET_ACHIEVEMENT] Fetching achievement by ID: {achievement_id}")
    result = await db.execute(
        select(Achievement)
        .options(selectinload(Achievement.user))
        .where(Achievement.id == achievement_id))

    achievement = result.scalar_one_or_none()

    if achievement:
        logger.info(f"[GET_ACHIEVEMENT] Found achievement {achievement.id}")
    else:
        logger.warning(f"[GET_ACHIEVEMENT] No achievement found with ID: {achievement_id}")
    return achievement


async def get_achievements_by_user(db: AsyncSession, user_id: uuid.UUID, limit: int = 5, offset: int = 0):
    logger.info(f"[GET_ACHIEVEMENTS_USER] Fetching achievements for user {user_id} limit={limit} offset={offset}")
    result = await db.execute(
        select(Achievement)
        .options(selectinload(Achievement.user))
        .where(Achievement.user_id == user_id)
        .offset(offset)
        .limit(limit)
    )
    achievements = result.scalars().all()
    logger.info(f"[GET_ACHIEVEMENTS_USER] Found {len(achievements)} achievements for user {user_id}")
    return achievements


async def get_filtered_achievements(
        db: AsyncSession,
        search: str = None,
        issuer: str = None,
        start_date: date = None,
        end_date: date = None,
        limit: int = 10,
        offset: int = 0
):
    logger.info("[FILTER_ACHIEVEMENTS] Filtering achievements")
    query = select(Achievement).options(selectinload(Achievement.user))

    if search:
        query = query.where(Achievement.title.ilike(f"%{search}%"))
        logger.info(f"[FILTER_ACHIEVEMENTS] Filter by search='{search}'")
    if issuer:
        query = query.where(Achievement.issuer_type.ilike(f"%{issuer}%"))
        logger.info(f"[FILTER_ACHIEVEMENTS] Filter by issuer='{issuer}'")
    if start_date and end_date:
        query = query.where(Achievement.date_awarded.between(start_date, end_date))
        logger.info(f"[FILTER_ACHIEVEMENTS] Filter by date range {start_date} - {end_date}")

    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    achievements = result.scalars().all()
    logger.info(f"[FILTER_ACHIEVEMENTS] Found {len(achievements)} achievements")
    return achievements


async def get_inprogress_achievements(db: AsyncSession, limit: int = 10, offset: int = 0):
    logger.info(f"[GET_INPROGRESS] Fetching in-progress achievements limit={limit} offset={offset}")
    result = await db.execute(
        select(Achievement)
        .options(selectinload(Achievement.user))
        .where(Achievement.status == AchievementStatus.inprogress)
        .offset(offset)
        .limit(limit)
    )
    achievements = result.scalars().all()
    logger.info(f"[GET_INPROGRESS] Found {len(achievements)} in-progress achievements")
    return achievements
