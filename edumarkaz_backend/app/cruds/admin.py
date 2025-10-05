import logging
import uuid
from typing import Optional, Type

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from edumarkaz_backend.app.models.admin import Admin
from edumarkaz_backend.app.schemas.admin import AdminCreate, AdminUpdate
from shared.app.cruds.utils.create_user import create_user

logger = logging.getLogger(__name__)


async def create_admin(db: AsyncSession, admin_data: AdminCreate) -> Admin:
    logger.info(f"Creating admin with user_id={admin_data.user_id}")
    result = await db.execute(select(Admin).where(Admin.id == admin_data.user_id))
    existing = result.scalars().first()
    if existing:
        logger.warning(f"Admin creation failed: user {admin_data.user_id} already exists as admin")
        raise ValueError("This user is already an admin")

    try:
        admin = await create_user(db, Admin, admin_data)
        logger.info(f"Admin created successfully: {admin.id}")
        return admin
    except Exception as e:
        logger.exception("Failed to create admin")
        raise


async def get_admin(db: AsyncSession, admin_id: uuid.UUID) -> Optional[Admin]:
    logger.debug(f"Fetching admin by id: {admin_id}")
    result = await db.execute(select(Admin).where(Admin.id == admin_id))
    admin = result.scalars().first()
    if admin:
        logger.info(f"Admin found: {admin.id}")
    else:
        logger.warning(f"Admin not found: {admin_id}")
    return admin


async def get_all_admins(
    db: AsyncSession, name: str = None, skip: int = 0, limit: int = 10
) -> tuple[list[Type[Admin]], int]:
    logger.debug(f"Fetching admins list with filter name={name}, skip={skip}, limit={limit}")
    query = select(Admin).options(selectinload(Admin.user))
    if name:
        query = query.where(Admin.name.ilike(f"%{name}%"))

    result = await db.execute(query.offset(skip).limit(limit))
    admins = result.scalars().all()

    count_query = select(func.count()).select_from(Admin)
    if name:
        count_query = count_query.where(Admin.name.ilike(f"%{name}%"))
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    logger.info(f"Fetched {len(admins)} admins (total: {total})")
    return admins, total


async def update_admin(db: AsyncSession, admin_id: uuid.UUID, admin_data: AdminUpdate) -> Optional[Admin]:
    logger.info(f"Updating admin: {admin_id}")
    result = await db.execute(select(Admin).where(Admin.id == admin_id))
    admin = result.scalars().first()
    if not admin:
        logger.warning(f"Admin not found for update: {admin_id}")
        return None

    for key, value in admin_data.model_dump(exclude_unset=True).items():
        setattr(admin, key, value)
    admin.updated_at = func.now()

    try:
        await db.commit()
        await db.refresh(admin)
        logger.info(f"Admin updated successfully: {admin.id}")
        return admin
    except SQLAlchemyError as e:
        logger.exception(f"Failed to update admin: {admin_id}")
        await db.rollback()
        raise


async def delete_admin(db: AsyncSession, admin_id: uuid.UUID) -> dict[str, str]:
    logger.info(f"Deleting admin: {admin_id}")
    result = await db.execute(select(Admin).where(Admin.id == admin_id))
    admin = result.scalars().first()
    if not admin:
        logger.warning(f"Admin not found for deletion: {admin_id}")
        return {"message": "Admin not found"}

    await db.delete(admin)
    await db.commit()
    logger.info(f"Admin deleted successfully: {admin_id}")
    return {"message": "Admin deleted successfully"}
