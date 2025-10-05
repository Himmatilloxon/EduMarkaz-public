# services/geocode_manager.py
import requests
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from shared.app.cruds.geocode import api_key_usage

GOOGLE_GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"
USAGE_LIMIT = 40_000

async def geocode(address: str, db: AsyncSession):
    key_obj = await api_key_usage.get_active_key(db)
    if not key_obj:
        raise HTTPException(status_code=429, detail="No active Google API key available")

    params = {"address": address, "key": key_obj.api_key}
    response = requests.get(GOOGLE_GEOCODE_URL, params=params)
    data = response.json()

    if data.get("status") == "OVER_QUERY_LIMIT":
        await api_key_usage.deactivate_key(db, key_obj)
        return geocode(address, db)

    await api_key_usage.increment_usage(db, key_obj)
    return data
