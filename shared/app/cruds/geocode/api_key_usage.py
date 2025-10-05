import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.app.models.geocode.api_key_usage import GoogleAPIKeyUsage
from shared.app.schemas.api_key_usage import APIKeyCreate

logger = logging.getLogger(__name__)


async def create_key(db: AsyncSession, schema: APIKeyCreate) -> GoogleAPIKeyUsage:
    result = await db.execute(select(GoogleAPIKeyUsage).where(GoogleAPIKeyUsage.api_key == schema.api_key))
    existing = result.scalars().first()
    if existing:
        logger.info(f"[API_KEY] Attempted to create existing key: {schema.api_key}")
        return existing

    key = GoogleAPIKeyUsage(api_key=schema.api_key)
    db.add(key)
    await db.commit()
    await db.refresh(key)
    logger.info(f"[API_KEY] Created new API key: {schema.api_key}")
    return key


async def list_keys(db: AsyncSession):
    result = await db.execute(select(GoogleAPIKeyUsage))
    keys = result.scalars().all()
    logger.info(f"[API_KEY] Listed {len(keys)} API keys")
    return keys


async def toggle_key(db: AsyncSession, api_key: str, active: bool):
    result = await db.execute(select(GoogleAPIKeyUsage).where(GoogleAPIKeyUsage.api_key == api_key))
    key = result.scalars().first()
    if key:
        key.active = active
        await db.commit()
        logger.info(f"[API_KEY] Toggled key {api_key} to {'active' if active else 'inactive'}")
        return key
    logger.warning(f"[API_KEY] Tried to toggle non-existent key: {api_key}")
    return None


async def get_active_key(db: AsyncSession) -> GoogleAPIKeyUsage:
    result = await db.execute(
        select(GoogleAPIKeyUsage)
        .where(GoogleAPIKeyUsage.active == True)
        .order_by(GoogleAPIKeyUsage.usage_count.asc())
    )
    key = result.scalars().first()
    if key:
        logger.debug(f"[API_KEY] Retrieved active key: {key.api_key} with usage count {key.usage_count}")
    else:
        logger.warning("[API_KEY] No active API key found")
    return key


async def increment_usage(db: AsyncSession, key: GoogleAPIKeyUsage):
    key.usage_count += 1
    await db.commit()
    await db.refresh(key)
    logger.debug(f"[API_KEY] Incremented usage for key {key.api_key} to {key.usage_count}")


async def reset_monthly_usage(db: AsyncSession):
    result = await db.execute(select(GoogleAPIKeyUsage))
    keys = result.scalars().all()
    for key in keys:
        key.usage_count = 0
        key.active = True
    await db.commit()
    logger.info(f"[API_KEY] Reset monthly usage for {len(keys)} API keys")


async def reset_usage(db: AsyncSession, api_key: str):
    result = await db.execute(
        select(GoogleAPIKeyUsage).where(GoogleAPIKeyUsage.api_key == api_key)
    )
    key = result.scalars().first()
    if key:
        key.usage_count = 0
        await db.commit()
        logger.info(f"[API_KEY] Reset usage for key: {api_key}")
        return key
    logger.warning(f"[API_KEY] Tried to reset usage for non-existent key: {api_key}")
    return None


async def deactivate_key(db: AsyncSession, key: GoogleAPIKeyUsage):
    key.active = False
    await db.commit()
    logger.info(f"[API_KEY] Deactivated key: {key.api_key}")


async def delete_key_completely(db: AsyncSession, api_key: str):
    result = await db.execute(select(GoogleAPIKeyUsage).where(GoogleAPIKeyUsage.api_key == api_key))
    keys = result.scalars().all()
    for key in keys:
        await db.delete(key)
    await db.commit()
    logger.info(f"[API_KEY] Deleted {len(keys)} records for key: {api_key}")
