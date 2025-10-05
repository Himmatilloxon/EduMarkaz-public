import asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.app.models.geocode.api_key_usage import GoogleAPIKeyUsage
from shared.service.geocode_manager import USAGE_LIMIT


class GeocodingKeyManager:
    def __init__(self):
        self.lock = asyncio.Lock()

    async def get_active_key(self, db: AsyncSession) -> str:
        async with self.lock:
            result = await db.execute(
                select(GoogleAPIKeyUsage)
                .where(GoogleAPIKeyUsage.active == True)
                .order_by(GoogleAPIKeyUsage.updated_at.asc())
            )
            keys = result.scalars().all()

            for key in keys:
                if key.usage_count < USAGE_LIMIT:
                    return key.api_key

            raise RuntimeError("All API keys have reached their monthly usage limit")

    async def increment_usage(self, db: AsyncSession, api_key: str, amount: int = 1):
        async with self.lock:
            result = await db.execute(
                select(GoogleAPIKeyUsage).where(GoogleAPIKeyUsage.api_key == api_key)
            )
            key_entry = result.scalar_one_or_none()
            if key_entry:
                key_entry.usage_count += amount
                await db.commit()

    async def mark_key_inactive(self, db: AsyncSession, api_key: str):
        async with self.lock:
            result = await db.execute(
                select(GoogleAPIKeyUsage).where(GoogleAPIKeyUsage.api_key == api_key)
            )
            key_entry = result.scalar_one_or_none()
            if key_entry:
                key_entry.active = False
                await db.commit()
