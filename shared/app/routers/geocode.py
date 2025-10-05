from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import get_db
from shared.app.schemas.geocode import AddressRequest, CoordinatesRequest
from shared.service.google_maps import geocode, reverse_geocode

router = APIRouter(prefix="/google-map", tags=["Geocoding"])

@router.post("/geocode")
async def get_geocode_location(
    body: AddressRequest,
    db: AsyncSession = Depends(get_db)
):

    result = await geocode(db, body.address)
    if not result:
        raise HTTPException(status_code=404, detail="Location not found")
    return result


@router.post("/reverse-geocode")
async def get_address_from_coordinates(
    body: CoordinatesRequest,
    db: AsyncSession = Depends(get_db),
):

    result = await reverse_geocode(db, lat=body.latitude, lon=body.longitude)
    if not result:
        raise HTTPException(status_code=404, detail="Address not found")
    return result