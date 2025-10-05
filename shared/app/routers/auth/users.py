import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from shared.database import get_db
from shared.app.models.auth.users import User
from shared.app.schemas.auth.users import (
    UserResponse, UserUpdate, UserStatus,
    UserCreate, UserShortResponse
)
from shared.enums import UserType
from shared.utils.security import hash_password, get_current_user
from edumarkaz_backend.app.cruds import users as crud_users

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

logger = logging.getLogger(__name__)

# ----------------- Me -----------------
@router.get("/me")
async def get_me(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"[GET /me] User requested self info: {current_user.id}")
    return {
        "id": current_user.id,
        "username": current_user.username,
        "phone_number": current_user.phone_number,
        "role": current_user.user_type
    }

# --------------- Statistics --------------
@router.get("/statistics")
async def get_user_statistics(db: AsyncSession = Depends(get_db)):

    return await crud_users.get_users_statistics(db)

# ----------------- Create -----------------
@router.post("/create", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="User not allowed to create user")

    logger.info(f"[POST /create] Creating user with username={user_data.username}")
    try:
        new_user_data = user_data.model_copy()
        new_user_data.password = hash_password(user_data.password)
        new_user = await crud_users.create_user(db, new_user_data)
        logger.info(f"User created successfully: {new_user.id}")
        return new_user
    except Exception as e:
        logger.warning(f"User creation failed: {e}")
        raise HTTPException(status_code=400, detail="User with this phone number or username already exists.")

# ----------------- Search Suggestions -----------------
@router.get("/search-suggestions", response_model=List[UserShortResponse])
async def search_user_suggestions(
    search: str = Query(..., min_length=1),
    user_type: Optional[UserType] = None,
    limit: int = Query(5, le=50),
    db: AsyncSession = Depends(get_db),
):
    logger.info(f"[GET /search-suggestions] Searching for '{search}' with type={user_type}")
    results = await crud_users.search_user_suggestions(
        db=db,
        search=search,
        user_type=user_type,
        limit=limit
    )
    logger.info(f"Search returned {len(results)} results")
    return results


# ----------------- Delete -----------------
@router.delete("/delete", status_code=status.HTTP_200_OK)
async def delete_user(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"[DELETE /delete] Deleting user {current_user.id}")
    user = await crud_users.get_user_by_id(db, current_user.id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    await crud_users.soft_delete_user(db, user)
    logger.info(f"User {current_user.id} deleted (soft)")


@router.delete("hard-delete", status_code=status.HTTP_200_OK)
async def hard_delete_user(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"[DELETE /hard-delete] Deleting user {current_user.id}")
    user = await crud_users.get_user_by_id(db, current_user.id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if user.user_type != UserType.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is not admin")

    await crud_users.delete_user(db, user.id)
    logger.info(f"User {current_user.id} deleted (hard)")


# ----------------- Update Current -----------------
@router.put("/update", response_model=UserResponse)
async def update_current_user(
    request: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"[PUT /update] User {current_user.id} updating profile")
    user = await crud_users.get_user_by_id(db, current_user.id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    update_data = request.model_copy()
    if update_data.password:
        update_data.password = hash_password(update_data.password)

    updated_user = await crud_users.update_user(db, user, update_data)
    logger.info(f"User {user.id} updated successfully")
    return updated_user


# ----------------- Change Status -----------------
@router.patch("/{user_id}/status", response_model=UserResponse)
async def change_user_status(
    user_id: uuid.UUID,
    user_status: UserStatus,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")

    logger.info(f"[PATCH /{user_id}/status] Changing status to {user_status}")
    user = await crud_users.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    updated_user = await crud_users.change_user_status(db, user, user_status)
    logger.info(f"User {user_id} status changed to {user_status}")
    return updated_user


# ----------------- Get One -----------------
@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"[GET /{user_id}] Fetching user")
    user = await crud_users.get_user_by_id(db, user_id)
    if not user:
        logger.warning(f"User {user_id} not found")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    logger.info(f"User {user_id} found")
    return user

# ----------------- Get All -----------------
@router.get("/", response_model=List[UserResponse])
async def get_all_users(
    skip: int = 0,
    limit: int = 10,
    search: Optional[str] = None,
    match_exact: bool = False,
    role: Optional[UserType] = None,
    user_status: Optional[UserStatus] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")

    logger.info(
        f"[GET /users] Admin {current_user.id} querying users: "
        f"search='{search}', exact={match_exact}, role={role}, status={user_status}, "
        f"skip={skip}, limit={limit}"
    )

    users = await crud_users.get_filtered_users(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        match_exact=match_exact,
        role=role,
        user_status=user_status
    )
    logger.info(f"[GET /users] Returned {len(users)} users")
    return users
