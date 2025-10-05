import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from edumarkaz_backend.app.schemas.review import ReviewCreate, ReviewOut, ReviewUpdate, ReviewTargetType
from edumarkaz_backend.app.cruds import review as review_crud
from shared.database import get_db
from shared.utils.security import get_current_user
from typing import List, Optional
from uuid import UUID

router = APIRouter(prefix="/reviews", tags=["Reviews"])
logger = logging.getLogger(__name__)


# === 1. Create ===
@router.post("/", response_model=ReviewOut)
async def post_review(review: ReviewCreate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    logger.info(f"[POST /reviews] User={current_user.id} is posting review: {review}")
    try:
        result = await review_crud.create_review(db, review, user_id=current_user.id)
        logger.info(f"[POST /reviews] Review created: {result}")
        return result
    except ValueError as e:
        logger.warning(f"[POST /reviews] Duplicate review attempt by user={current_user.id} for {review.reviewed_type}:{review.reviewed_id}")
        raise HTTPException(status_code=400, detail=str(e))


# === 2. Read ===
@router.get("/{reviewed_type}/{reviewed_id}/reviews", response_model=List[ReviewOut])
async def list_reviews(
    reviewed_id: UUID,
    reviewed_type: ReviewTargetType,
    limit: int = Query(5, ge=1, le=100),
    skip: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"[GET /reviews] Fetching reviews for {reviewed_type}:{reviewed_id}, limit={limit}, skip={skip}")
    results = await review_crud.get_reviews(db, reviewed_id, reviewed_type, limit, skip)
    logger.info(f"[GET /reviews] Found {len(results)} reviews")
    return results

@router.get("/my-review/{reviewed_type}/{reviewed_id}", response_model=Optional[ReviewOut])
async def get_my_review(
    reviewed_type: ReviewTargetType,
    reviewed_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    logger.info(f"[get_my_review] Fetching review by user {current_user.id} for {reviewed_type} {reviewed_id}")
    review = await review_crud.get_user_review(db, reviewed_type, reviewed_id, current_user.id)
    logger.info(f"[get_my_review] Found: {review is not None}")
    return review


# === 3. Check ===
@router.get("/is-reviewed/{reviewed_type}/{reviewed_id}")
async def is_reviewed(
    reviewed_type: ReviewTargetType,
    reviewed_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    logger.info(f"[is_reviewed] Check if user {current_user.id} reviewed {reviewed_type} {reviewed_id}")
    exists = await review_crud.is_user_reviewed(db, reviewed_type, reviewed_id, current_user.id)
    logger.info(f"[is_reviewed] Result: {exists}")
    return {"is_reviewed": exists}


# === 4. Update ===
@router.put("/{review_id}", response_model=ReviewOut)
async def edit_review(review_id: UUID, update: ReviewUpdate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    logger.info(f"[PUT /reviews] User={current_user.id} updating review {review_id} with {update}")
    review = await review_crud.get_review_by_id(db, review_id)
    if not review:
        raise HTTPException(status_code=404, detail=f"Review id {review_id} not found")

    if current_user.id != review.user_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to update review {review_id}")

    updated = await review_crud.update_review(db, review_id, current_user.id, update)
    if not updated:
        logger.warning(f"[PUT /reviews] Review not found or unauthorized: {review_id} by user={current_user.id}")
        raise HTTPException(status_code=404, detail="Review not found or not authorized")
    logger.info(f"[PUT /reviews] Review updated successfully: {updated}")
    return updated


# === 5. Delete ===
@router.delete("/{review_id}")
async def remove_review(review_id: UUID, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    review = await review_crud.get_review_by_id(db, review_id)
    if not review:
        raise HTTPException(status_code=404, detail=f"Review id {review_id} not found")

    if current_user.id != review.user_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to delete review {review_id}")

    logger.info(f"[DELETE /reviews] User={current_user.id} attempting to delete review {review_id}")
    success = await review_crud.delete_review(db, review_id, current_user.id)
    if not success:
        logger.warning(f"[DELETE /reviews] Review not found or unauthorized: {review_id} by user={current_user.id}")
        raise HTTPException(status_code=404, detail="Review not found or not authorized")
    logger.info(f"[DELETE /reviews] Review {review_id} deleted by user={current_user.id}")
    return {"detail": "Review deleted"}
