# backend/services/google_maps.py

import requests
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from shared.app.cruds.geocode.geocode_cashe import get_by_latlon, save_geocode, get_by_address
from shared.service.geocoding_key_manager import GeocodingKeyManager
from shared.utils.env_loader import load_env

load_env()
key_manager = GeocodingKeyManager()


async def reverse_geocode(db: AsyncSession, lat: float, lon: float) -> Optional[dict]:
    # 1. Check cache
    cached = await get_by_latlon(db, lat, lon)
    if cached:
        result = {
            "city": cached.city,
            "region": cached.region,
            "country": cached.country,
            "address": cached.address
        }

        print(f"Cashed result in reverse_geocoding: {result}")
        return result

    # 2. Make API request
    api_key = None
    try:
        api_key = await key_manager.get_active_key(db)
        url = f"https://maps.googleapis.com/maps/api/geocode/json?latlng={lat},{lon}&key={api_key}"
        response = requests.get(url)
        response.raise_for_status()

        # Record usage
        await key_manager.increment_usage(db, api_key)
    except requests.HTTPError as e:
        # Optionally mark key as invalid or try next key
        await key_manager.mark_key_inactive(db, api_key)
        raise

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        if data["results"]:
            components = data["results"][0]["address_components"]
            formatted_address = data["results"][0].get("formatted_address")
            result = {
                "city": None,
                "region": None,
                "country": None,
                "address": formatted_address
            }

            for comp in components:
                if "locality" in comp["types"]:
                    result["city"] = comp["long_name"]
                elif "administrative_area_level_1" in comp["types"]:
                    result["region"] = comp["long_name"]
                elif "country" in comp["types"]:
                    result["country"] = comp["long_name"]

            # 3. Cache result with address
            await save_geocode(
                db,
                lat=lat,
                lon=lon,
                city=result["city"],
                region=result["region"],
                country=result["country"],
                address=result["address"]
            )
            print(f"Result of reverse_geocoding: {result}")
            return result
    except Exception as e:
        print(f"Reverse geocoding failed: {e}")
    return None


async def geocode(db: AsyncSession, address: str) -> Optional[dict]:
    # 1. Check cache
    cached = await get_by_address(db, address)
    if cached and cached.lat is not None and cached.lon is not None:
        return {
            "latitude": cached.lat,
            "longitude": cached.lon,
            "city": cached.city,
            "region": cached.region,
            "country": cached.country
        }

    # 2. Make API request
    api_key = None
    try:
        api_key = await key_manager.get_active_key(db)
        url = f"https://maps.googleapis.com/maps/api/geocode/json?address={address}&key={api_key}"
        response = requests.get(url)
        response.raise_for_status()

        # Record usage
        await key_manager.increment_usage(db, api_key)
    except requests.HTTPError as e:
        # Optionally mark key as invalid or try next key
        await key_manager.mark_key_inactive(db, api_key)
        raise

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        if data["results"]:
            location = data["results"][0]["geometry"]["location"]
            components = data["results"][0]["address_components"]
            result = {
                "lat": location["lat"],
                "lon": location["lon"],
                "city": None,
                "region": None,
                "country": None
            }
            for comp in components:
                if "locality" in comp["types"]:
                    result["city"] = comp["long_name"]
                elif "administrative_area_level_1" in comp["types"]:
                    result["region"] = comp["long_name"]
                elif "country" in comp["types"]:
                    result["country"] = comp["long_name"]

            # 3. Cache result
            await save_geocode(
                db,
                address=address,
                lat=result["lat"],
                lon=result["lon"],
                city=result["city"],
                region=result["region"],
                country=result["country"]
            )
            return result
    except Exception as e:
        print(f"Geocoding failed: {e}")
    return None
