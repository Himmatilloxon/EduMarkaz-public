import logging

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import List

from shared.database import get_db
from shared.enums import UserType, PlatformType
from edumarkaz_backend.app.schemas.app_version import (
    AppVersionCreate, AppVersionUpdate, AppVersionResponse
)
from edumarkaz_backend.app.cruds import app_version
from shared.utils.security import get_current_user

router = APIRouter(prefix="/version", tags=["App Version"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=AppVersionResponse)
async def create_version(
    data: AppVersionCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        logger.info(f"User {current_user.username} is not admin")

    return await app_version.create_version(db, data)

@router.put("/{version_id}", response_model=AppVersionResponse)
async def update_version(
    version_id: UUID,
    data: AppVersionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        logger.info(f"User {current_user.username} is not admin")
    return await app_version.update_version(db, version_id, data)

@router.get("/", response_model=List[AppVersionResponse])
async def list_versions(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        logger.info(f"User {current_user.username} is not admin")
    return await app_version.get_all_versions(db)

@router.get("/check", response_model=AppVersionResponse)
async def check_version(
    platform: PlatformType = Query(None),
    db: AsyncSession = Depends(get_db)
):
    latest = await app_version.get_latest_version(db, platform)
    if not latest:
        raise HTTPException(status_code=404, detail="No version found for platform")
    return latest
