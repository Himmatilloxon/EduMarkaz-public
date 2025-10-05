import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from edumarkaz_backend.app.schemas.course import ShortCourseOut
from edumarkaz_backend.app.schemas.saved import SavedOut, SavedTargetType
from edumarkaz_backend.app.cruds import saved as crud_saved
from shared.database import get_db
from shared.utils.security import get_current_user

router = APIRouter(prefix="/saved", tags=["Saved"])
logger = logging.getLogger(__name__)

@router.get("/{user_id}/courses", response_model=List[ShortCourseOut])
async def get_my_saved_courses(
    user_id: UUID,
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"User {user_id} requested saved courses")
    courses = await crud_saved.get_saved_courses_by_user(db, user_id, skip, limit)
    if not courses:
        logger.info(f"No saved courses found for user {user_id}")
    return [ShortCourseOut.from_orm_custom(course) for course in courses]


@router.get("/{target_type}/{target_id}/is_saved")
async def is_saved(
    target_id: UUID,
    target_type: SavedTargetType,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    saved = await crud_saved.is_item_saved(db, current_user.id, target_id, target_type)
    logger.info(f"Check if saved: user {current_user.id}, {target_type=} {target_id=}, result={saved}")
    return {"saved": saved}


@router.get("/{target_type}/{target_id}/count")
async def saved_count(
    target_id: UUID,
    target_type: SavedTargetType,
    db: AsyncSession = Depends(get_db)
):
    count = await crud_saved.get_saved_count(db, target_id, target_type)
    logger.info(f"Saved count for {target_type=} {target_id=} is {count}")
    return {"count": count}


@router.post("/{target_type}/{target_id}", response_model=SavedOut)
async def save_item(
    target_id: UUID,
    target_type: SavedTargetType,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    logger.info(f"User {current_user.id} trying to save {target_type=} {target_id=}")
    try:
        saved = await crud_saved.save_item(db, current_user.id, target_id, target_type)
        logger.info(f"Item saved: {saved}")
        return saved
    except IntegrityError:
        await db.rollback()
        logger.warning(f"User {current_user.id} already saved {target_type=} {target_id=}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item already saved"
        )


@router.delete("/{target_type}/{target_id}")
async def unsave_item(
    target_id: UUID,
    target_type: SavedTargetType,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    target = await crud_saved.get_saved_by_id(db, target_id)
    if not target:
        raise HTTPException(status_code=404, detail="Item not found")

    if current_user.id != target.user_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to delete review {target_id}")

    logger.info(f"User {current_user.id} attempting to unsave {target_type=} {target_id=}")
    saved = await crud_saved.unsave_item(db, current_user.id, target_id, target_type)
    if not saved:
        logger.warning(f"Saved item not found for {current_user.id=} {target_type=} {target_id=}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved item not found"
        )
    logger.info(f"Item unsaved for {current_user.id=} {target_type=} {target_id=}")
    return {"detail": "Item unsaved"}


@router.get("/", response_model=List[SavedOut])
async def get_my_saved_items(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    logger.info(f"Getting saved items for user {current_user.id}")
    return await crud_saved.get_saved_items_by_user(db, current_user.id)
