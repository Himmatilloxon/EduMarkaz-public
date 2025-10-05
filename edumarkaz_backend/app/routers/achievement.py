import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import get_db
from shared.enums import UserType
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.achievement import AchievementCreate, AchievementUpdate, AchievementResponse
from edumarkaz_backend.app.cruds import achievement as cruds
from typing import List, Optional
from datetime import date

from shared.utils.security import get_current_user

router = APIRouter(prefix="/achievement", tags=["achievement"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=AchievementResponse)
async def create_achievement(
    achievement_data: AchievementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type == UserType.admin or current_user.id != achievement_data.user_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to create achievement")

    logger.info(f"Incoming achievement data: {achievement_data}")

    result = await cruds.create_achievement(db, achievement_data)

    logger.info(f"Achievement created: {result}")
    return result


@router.put("/{achievement_id}", response_model=AchievementResponse)
async def update_achievement(
    achievement_id: uuid.UUID,
    achievement_data: AchievementUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != achievement_data.user_id:
        logger.info(f"Achievement {achievement_data.id} doesn't belong to user {achievement_data.user_id}")
        raise HTTPException(status_code=403, detail="Not allowed")

    logger.info(f"Attempting to update achievement {achievement_id} with data: {achievement_data}")
    achievement = await cruds.get_achievement_by_id(db, achievement_id)
    if not achievement:
        logger.warning(f"Achievement {achievement_id} not found.")
        raise HTTPException(status_code=404, detail="Achievement not found")

    updated = await cruds.update_achievement(db, achievement, achievement_data)
    logger.info(f"Achievement {achievement_id} successfully updated.\n{updated}")
    return updated


@router.delete("/{achievement_id}")
async def delete_achievement(
    achievement_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"Attempting to delete achievement {achievement_id}")
    achievement = await cruds.get_achievement_by_id(db, achievement_id)
    if not achievement:
        logger.warning(f"Achievement {achievement_id} not found.")
        raise HTTPException(status_code=404, detail="Achievement not found")

    if current_user.id != achievement.user_id:
        logger.info(f"Achievement {achievement.id} doesn't belong to user {current_user.id}")
        raise HTTPException(status_code=403, detail="Not allowed")

    result = await cruds.delete_achievement(db, achievement)
    logger.info(f"Achievement {achievement_id} deleted successfully.")
    return result


@router.get("/inprogress", response_model=List[AchievementResponse])
async def get_inprogress_achievements(
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to get inprogress achievements without admin rights")
        raise HTTPException(status_code=403, detail="Only admins can get inprogress achievements")
    logger.info(f"Fetching in-progress achievements with limit={limit}, skip={skip}")
    results = await cruds.get_inprogress_achievements(db, limit, skip)
    logger.info(f"Fetched inprogress achievements: {results}")
    return results


@router.get("/{achievement_id}", response_model=AchievementResponse)
async def get_achievement(achievement_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"Fetching achievement with ID: {achievement_id}")
    achievement = await cruds.get_achievement_by_id(db, achievement_id)
    if not achievement:
        logger.warning(f"Achievement {achievement_id} not found.")
        raise HTTPException(status_code=404, detail="Achievement not found")
    logger.info(f"Fetched achievement {achievement_id} successfully found:\n{achievement}")
    return achievement


@router.get("/user/{user_id}", response_model=List[AchievementResponse])
async def get_achievements_by_user(user_id: uuid.UUID, limit: int = 10, skip: int = 0, db: AsyncSession = Depends(get_db)):
    logger.info(f"Fetching achievements for user {user_id} with limit={limit}, skip={skip}")
    results = await cruds.get_achievements_by_user(db, user_id, limit, skip)
    logger.info(f"Fetched achievements for user {user_id} successfully found: {len(results)}")
    return results


@router.get("/", response_model=List[AchievementResponse])
async def get_filtered_achievements(
    search: Optional[str] = None,
    issuer: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"Filtering achievements with search={search}, issuer={issuer}, start_date={start_date}, end_date={end_date}, limit={limit}, skip={skip}")
    return await cruds.get_filtered_achievements(db, search, issuer, start_date, end_date, limit, skip)
