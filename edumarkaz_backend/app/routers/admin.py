import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from shared.database import get_db, logger
from shared.enums import UserType
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.admin import AdminCreate, AdminUpdate, AdminResponse, PaginatedAdminResponse
from edumarkaz_backend.app.cruds import admin as crud_admin
from shared.utils.security import get_current_user

router = APIRouter(prefix="/admins", tags=["Admins"])

@router.post("/", response_model=AdminResponse)
async def create_admin(
    admin_data: AdminCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to create admin {admin_data.id}")
        raise HTTPException(status_code=403, detail="Only admins can create admins")
    return await crud_admin.create_admin(db, admin_data)

@router.put("/{admin_id}", response_model=AdminResponse)
async def update_admin(
    admin_id: uuid.UUID,
    admin_data: AdminUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to update admin {admin_id}")
        raise HTTPException(status_code=403, detail="Only admins can update admins")
    existing_admin = await crud_admin.get_admin(db, admin_id)
    if not existing_admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    return await crud_admin.update_admin(db, admin_id, admin_data)

@router.delete("/{admin_id}")
async def delete_admin(
    admin_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to delete admin {admin_id}")
        raise HTTPException(status_code=403, detail="Only admins can delete admins")

    existing_admin = await crud_admin.get_admin(db, admin_id)
    if not existing_admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    return await crud_admin.delete_admin(db, admin_id)

@router.get("/{admin_id}", response_model=AdminResponse)
async def get_admin_by_id(
    admin_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to get admin {admin_id}")
        raise HTTPException(status_code=403, detail="Only admins can get admins")

    admin = await crud_admin.get_admin(db, admin_id)
    if not admin:
        raise HTTPException(status_code=404, detail="Admin not found")
    return admin

@router.get("/", response_model=PaginatedAdminResponse)
async def get_all_admins(
    db: AsyncSession = Depends(get_db),
    name: Optional[str] = Query(None, description="Filter by name"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, le=100),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to get all admin {name}")
        raise HTTPException(status_code=403, detail="Only admins can get all admins")

    skip = (page - 1) * limit
    admins, total = await crud_admin.get_all_admins(db, name=name, skip=skip, limit=limit)
    return {
        "total": total,
        "page": page,
        "size": limit,
        "admins": admins
    }