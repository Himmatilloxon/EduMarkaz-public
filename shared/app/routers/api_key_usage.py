import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from shared.database import get_db
from shared.enums import UserType
from shared.app.models.auth.users import User
from shared.app.schemas.api_key_usage import APIKeyResponse, APIKeyCreate, APIKeyToggle
from shared.app.cruds.geocode import api_key_usage as crud
from shared.utils.security import get_current_user

router = APIRouter(prefix="/api-keys", tags=["Admin API Keys"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=APIKeyResponse)
async def add_api_key(
    schema: APIKeyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Only admins can add API keys")

    logger.info(f"🔐 Adding new API key: {schema.api_key}")
    key = await crud.create_key(db, schema)
    logger.info(f"✅ API key created: {key.api_key}")
    return key

@router.get("/", response_model=List[APIKeyResponse])
async def get_keys(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Only admins can get API keys")

    logger.info("📄 Listing all API keys")
    keys = await crud.list_keys(db)
    logger.info(f"✅ {len(keys)} API keys retrieved")
    return keys

@router.patch("/{api_key}/toggle", response_model=APIKeyResponse)
async def toggle_key(
    api_key: str, payload: APIKeyToggle,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Only admins can toggle API keys")

    logger.info(f"🔁 Toggling API key: {api_key} to {'active' if payload.active else 'inactive'}")
    key = await crud.toggle_key(db, api_key, payload.active)
    if not key:
        logger.warning(f"❌ API key not found for toggle: {api_key}")
        raise HTTPException(status_code=404, detail="Key not found")
    logger.info(f"✅ API key {api_key} toggled to {'active' if key.active else 'inactive'}")
    return key

@router.patch("/{api_key}/reset", response_model=APIKeyResponse)
async def reset_usage(
    api_key: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Only admins can reset API keys")

    logger.info(f"♻️ Resetting usage for API key: {api_key}")
    key = await crud.reset_usage(db, api_key)
    if not key:
        logger.warning(f"❌ API key not found for reset: {api_key}")
        raise HTTPException(status_code=404, detail="Key not found")
    logger.info(f"✅ Usage reset for API key: {api_key}")
    return key

@router.delete("/{api_key}")
async def delete_api_key(
    api_key: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Only admins can delete API keys")

    logger.info(f"🗑️ Deleting API key: {api_key} and its usage history")
    await crud.delete_key_completely(db, api_key)
    logger.info(f"✅ API key {api_key} deleted successfully")
    return {"detail": "Key and all usage history deleted"}
