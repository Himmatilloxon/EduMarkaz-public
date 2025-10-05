import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import get_db
from edumarkaz_backend.app.schemas.course import ShortCourseOut
from shared.utils.security import get_current_user
from edumarkaz_backend.app.schemas.like import LikeOut
from edumarkaz_backend.app.cruds import like as like_crud
from edumarkaz_backend.app.models.like import LikeTargetType
from uuid import UUID

router = APIRouter(prefix="/likes", tags=["Likes"])
logger = logging.getLogger(__name__)

@router.get("/{user_id}/courses", response_model=List[ShortCourseOut])
async def get_my_liked_courses(
    user_id: UUID,
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"User {user_id} requested liked courses")
    courses = await like_crud.get_liked_courses_by_user(db, user_id, skip, limit)
    if not courses:
        logger.info(f"No liked courses found for user {user_id}")
    return [ShortCourseOut.from_orm_custom(course) for course in courses]

@router.get("/{target_type}/{target_id}/is_liked")
async def is_liked(
    target_id: UUID,
    target_type: LikeTargetType,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    liked = await like_crud.is_liked_by_user(db, current_user.id, target_id, target_type)
    logger.info(f"User {current_user.id} {'has' if liked else 'has not'} liked {target_type=} {target_id=}")
    return {"liked": liked}


@router.get("/{target_type}/{target_id}/count")
async def like_count(
    target_id: UUID,
    target_type: LikeTargetType,
    db: AsyncSession = Depends(get_db)
):
    count = await like_crud.get_like_count(db, target_id, target_type)
    logger.info(f"Like count for {target_type=} {target_id=} is {count}")
    return {"count": count}


@router.post("/{target_type}/{target_id}")
async def like_item(
    target_id: UUID,
    target_type: LikeTargetType,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    existing_like = await like_crud.is_liked_by_user(db, current_user.id, target_id, target_type)
    if existing_like:
        logger.info(f"User {current_user.id} already liked {target_type=} {target_id=}")
        raise HTTPException(status_code=400, detail="Item already liked")
    logger.info(f"User {current_user.id} likes {target_type=} {target_id=}")
    return await like_crud.add_like(db, current_user.id, target_id, target_type)


@router.delete("/{target_type}/{target_id}")
async def unlike_item(
    target_id: UUID,
    target_type: LikeTargetType,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    target = await like_crud.get_like_by_id(db, target_id, target_type)
    if not target:
        logger.info(f"User {current_user.id} not liked {target_type=} {target_id=}")
        raise HTTPException(status_code=400, detail="Item not liked")

    if target.user_id != current_user.id:
        logger.info(f"User {current_user.id} not liked {target_type=} {target_id=}")
        raise HTTPException(status_code=400, detail="Item not liked")

    logger.info(f"User {current_user.id} unlikes {target_type=} {target_id=}")
    success = await like_crud.remove_like(db, current_user.id, target_id, target_type)
    if not success:
        logger.warning(f"Like not found for {current_user.id=} {target_type=} {target_id=}")
        raise HTTPException(status_code=404, detail="Like not found")
    return {"detail": "Like removed"}


@router.get("/", response_model=List[LikeOut])
async def get_my_liked_items(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    logger.info(f"Getting liked items for user {current_user.id}")
    return await like_crud.get_liked_items_by_user(db, current_user.id)
