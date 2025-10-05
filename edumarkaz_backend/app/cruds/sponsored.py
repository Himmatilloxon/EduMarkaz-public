from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from uuid import UUID
from datetime import datetime, timezone

from edumarkaz_backend.app.cruds.file import delete_files_by_target
from edumarkaz_backend.app.models.sponsored import Sponsored
from edumarkaz_backend.app.schemas.sponsored import SponsoredAdCreate, SponsoredAdUpdate
from shared.enums import AdStatus, FileTargetType


async def create_sponsored_ad(db: AsyncSession, data: SponsoredAdCreate, user_id: UUID) -> Sponsored:
    new_ad = Sponsored(**data.model_dump(), created_by_id=user_id)
    db.add(new_ad)
    await db.commit()
    await db.refresh(new_ad)
    return new_ad


async def update_sponsored_ad(db: AsyncSession, ad_id: UUID, data: SponsoredAdUpdate) -> Sponsored | None:
    result = await db.execute(select(Sponsored).where(Sponsored.id == ad_id))
    ad = result.scalar_one_or_none()
    if not ad:
        return None

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(ad, field, value)

    await db.commit()
    await db.refresh(ad)
    return ad


async def delete_sponsored_ad(db: AsyncSession, ad_id: UUID) -> None:
    result = await db.execute(select(Sponsored).where(Sponsored.id == ad_id))
    ad = result.scalar_one_or_none()
    if ad:
        await delete_files_by_target(db, ad_id, FileTargetType.sponsored)

        await db.delete(ad)
        await db.commit()

async def get_ads_created_by_user(
    db: AsyncSession,
    user_id: UUID
) -> List[Sponsored]:
    """Fetch all sponsored ads created by a given user."""
    result = await db.execute(
        select(Sponsored).where(Sponsored.created_by_id == user_id)
    )
    return result.scalars().all()

async def list_sponsored_ads(db: AsyncSession, status: AdStatus = None) -> List[Sponsored]:
    stmt = select(Sponsored)
    if status:
        stmt = stmt.where(Sponsored.status == status)
    stmt = stmt.order_by(Sponsored.created_at.desc())
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_sponsored_ad(db: AsyncSession, ad_id: UUID) -> Sponsored | None:
    result = await db.execute(select(Sponsored).where(Sponsored.id == ad_id))
    return result.scalar_one_or_none()


async def get_active_ads(db: AsyncSession) -> List[Sponsored]:
    now = datetime.now(timezone.utc)
    stmt = select(Sponsored).where(
        and_(
            Sponsored.status == AdStatus.active,
            Sponsored.start_date <= now,
            Sponsored.end_date >= now
        )
    ).order_by(Sponsored.priority_score.desc())
    result = await db.execute(stmt)
    return result.scalars().all()


async def increment_ad_click(db: AsyncSession, ad_id: UUID):
    ad = await get_sponsored_ad(db, ad_id)
    if ad:
        ad.clicks += 1
        await db.commit()


async def increment_ad_impression(db: AsyncSession, ad_id: UUID):
    ad = await get_sponsored_ad(db, ad_id)
    if ad:
        ad.impressions += 1
        await db.commit()
