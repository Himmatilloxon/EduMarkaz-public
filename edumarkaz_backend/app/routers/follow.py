import logging

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from shared.database import get_db
from shared.enums import UserType
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.follow import FollowOut, FollowCountResponse
from edumarkaz_backend.app.cruds.follow import (
    create_follow,
    get_user_follows,
    delete_follow,
    get_all_follows,
    count_user_follows,
    count_followers_of_user, is_followed_by_user, delete_follow_by_center,
)
from shared.utils.security import get_current_user

router = APIRouter(prefix="/follows", tags=["Follows"])
logger = logging.getLogger(__name__)


@router.get("/center/{target_id}/is_followed")
async def is_followed(
    target_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    followed = await is_followed_by_user(db, current_user.id, target_id)
    logger.info(f"User {current_user.id} {'is' if followed else 'is not'} following center {target_id}")
    return {"followed": followed}


@router.get("/followers-count/{user_id}", response_model=FollowCountResponse)
async def get_follower_count(
    user_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    count = await count_followers_of_user(db, user_id)
    return FollowCountResponse(followed_id=user_id, count=count)


@router.get("/following-count/{user_id}", response_model=FollowCountResponse)
async def get_following_count(
    user_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    count = await count_user_follows(db, user_id)
    return FollowCountResponse(followed_id=user_id, count=count)


@router.get("/me", response_model=List[FollowOut])
async def get_my_follows(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await get_user_follows(db, current_user.id)


@router.get("/", response_model=List[FollowOut])
async def get_all(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Only admin can access all follows")
    return await get_all_follows(db, skip=skip, limit=limit)


@router.post("/{followed_id}", response_model=FollowOut)
async def follow(
    followed_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if followed_id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot follow yourself")

    followed = await create_follow(db, current_user.id, followed_id)
    if not followed:
        raise HTTPException(status_code=400, detail="Already followed")
    return followed


@router.delete("/center/{followed_id}", status_code=status.HTTP_200_OK)
async def unfollow_by_center(
    followed_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"User {current_user.id} requested to unfollow center {followed_id}")
    success = await delete_follow_by_center(db, current_user.id, followed_id)
    if not success:
        logger.error(f"Unfollow failed: follow not found for user {current_user.id} and center {followed_id}")
        raise HTTPException(status_code=404, detail="Follow not found or not yours")
    logger.info(f"User {current_user.id} unfollowed center {followed_id}")
    return {"detail": "Unfollowed"}


@router.delete("/{follow_id}", status_code=status.HTTP_200_OK)
async def unfollow(
    follow_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    success = await delete_follow(db, current_user.id, follow_id)
    if not success:
        raise HTTPException(status_code=404, detail="Follow not found or not yours")
    return {"detail": "Unfollowed"}