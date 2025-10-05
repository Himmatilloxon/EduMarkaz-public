import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from fastapi import HTTPException
from uuid import UUID

from shared.enums import PlatformType
from edumarkaz_backend.app.models.app_version import AppVersion
from edumarkaz_backend.app.schemas.app_version import AppVersionCreate, AppVersionUpdate

logger = logging.getLogger(__name__)


async def create_version(db: AsyncSession, data: AppVersionCreate) -> AppVersion:
    logger.info(f"Creating new app version for platform={data.platform}, version={data.version}")
    version = AppVersion(**data.model_dump())
    db.add(version)
    try:
        await db.commit()
        await db.refresh(version)
        logger.info(f"App version created successfully with ID={version.id}")
        return version
    except SQLAlchemyError:
        logger.exception("Failed to create app version")
        await db.rollback()
        raise


async def update_version(db: AsyncSession, version_id: UUID, data: AppVersionUpdate) -> AppVersion:
    logger.info(f"Updating app version with ID={version_id}")
    result = await db.execute(select(AppVersion).where(AppVersion.id == str(version_id)))
    version = result.scalars().first()

    if not version:
        logger.warning(f"App version not found: {version_id}")
        raise HTTPException(status_code=404, detail="Version not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(version, field, value)

    try:
        await db.commit()
        await db.refresh(version)
        logger.info(f"App version updated successfully: {version.id}")
        return version
    except SQLAlchemyError:
        logger.exception(f"Failed to update app version: {version_id}")
        await db.rollback()
        raise


async def get_latest_version(db: AsyncSession, platform: PlatformType) -> AppVersion | None:
    logger.debug(f"Fetching latest app version for platform: {platform}")
    result = await db.execute(
        select(AppVersion)
        .where(AppVersion.platform == platform)
        .order_by(AppVersion.created_at.desc())
        .limit(1)
    )
    version = result.scalars().first()
    if version:
        logger.info(f"Latest version for {platform}: {version.version}")
    else:
        logger.warning(f"No versions found for platform: {platform}")
    return version


async def get_all_versions(db: AsyncSession) -> list[AppVersion]:
    logger.debug("Fetching all app versions")
    result = await db.execute(select(AppVersion))
    versions = result.scalars().all()
    logger.info(f"Total versions fetched: {len(versions)}")
    return versions
