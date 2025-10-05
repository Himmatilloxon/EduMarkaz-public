from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from shared.database import get_db
from edumarkaz_backend.app.schemas.sponsored import (
    SponsoredAdCreate, SponsoredAdUpdate, SponsoredAdOut
)
from shared.enums import AdStatus, UserType
from shared.utils.security import get_current_user

from edumarkaz_backend.app.cruds import sponsored as crud_sponsored

router = APIRouter(prefix="/sponsored", tags=["Sponsored"])


@router.post("/", response_model=SponsoredAdOut)
async def create_ad(data: SponsoredAdCreate, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    if user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail=f"User {user.id} not allowed to create ad")

    return await crud_sponsored.create_sponsored_ad(db, data, user.id)

@router.put("/{ad_id}", response_model=SponsoredAdOut)
async def update_ad(ad_id: UUID, data: SponsoredAdUpdate, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    if user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail=f"User {user.id} not allowed to update ad")

    ad = await crud_sponsored.get_sponsored_ad(db, ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Sponsored ad not found")

    return await crud_sponsored.update_sponsored_ad(db, ad_id, data)

@router.delete("/{ad_id}")
async def delete_ad(ad_id: UUID, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    if user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail=f"User {user.id} not allowed to update ad")

    ad = await crud_sponsored.get_sponsored_ad(db, ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Sponsored ad not found")

    await crud_sponsored.delete_sponsored_ad(db, ad_id)
    return {"detail": "Deleted successfully"}

@router.get("/active", response_model=List[SponsoredAdOut])
async def get_active_advertisements(db: AsyncSession = Depends(get_db)):
    return await crud_sponsored.get_active_ads(db)

@router.get("/", response_model=List[SponsoredAdOut])
async def get_ads(status: AdStatus = Query(None), db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    if user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail=f"User {user.id} not allowed to update ad")
    return await crud_sponsored.list_sponsored_ads(db, status)

@router.get("/{ad_id}", response_model=SponsoredAdOut)
async def get_ad(ad_id: UUID, db: AsyncSession = Depends(get_db), user=Depends(get_current_user)):
    if user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail=f"User {user.id} not allowed to update ad")
    ad = await crud_sponsored.get_sponsored_ad(db, ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Sponsored ad not found")
    return await crud_sponsored.get_sponsored_ad(db, ad_id)

@router.post("/{ad_id}/click")
async def track_click(ad_id: UUID, db: AsyncSession = Depends(get_db)):
    await crud_sponsored.increment_ad_click(db, ad_id)
    return {"detail": "Click recorded"}

@router.post("/{ad_id}/impression")
async def track_impression(ad_id: UUID, db: AsyncSession = Depends(get_db)):
    await crud_sponsored.increment_ad_impression(db, ad_id)
    return {"detail": "Impression recorded"}