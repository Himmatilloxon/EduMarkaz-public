import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from shared.app.models.geocode.geocode_cashe import GeocodeCache

logger = logging.getLogger(__name__)


async def get_by_latlon(db: AsyncSession, lat: float, lon: float):
    result = await db.execute(
        select(GeocodeCache).filter_by(lat=lat, lon=lon)
    )
    geocode = result.scalars().first()
    if geocode:
        logger.debug(f"[GEOCODE_CACHE] Found entry for lat={lat}, lon={lon}")
    else:
        logger.info(f"[GEOCODE_CACHE] No cache entry found for lat={lat}, lon={lon}")
    return geocode


async def get_by_address(db: AsyncSession, address: str):
    result = await db.execute(
        select(GeocodeCache).filter_by(address=address)
    )
    geocode = result.scalars().first()
    if geocode:
        logger.debug(f"[GEOCODE_CACHE] Found entry for address='{address}'")
    else:
        logger.info(f"[GEOCODE_CACHE] No cache entry found for address='{address}'")
    return geocode


async def save_geocode(
    db: AsyncSession,
    lat: float = None,
    lon: float = None,
    address: str = None,
    city: str = None,
    region: str = None,
    country: str = None,
):
    entry = GeocodeCache(
        lat=lat, lon=lon, address=address,
        city=city, region=region, country=country
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    logger.info(f"[GEOCODE_CACHE] Saved new geocode entry: lat={lat}, lon={lon}, address='{address}'")
    return entry
