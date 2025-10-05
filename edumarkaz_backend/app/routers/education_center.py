import logging
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from edumarkaz_backend.app.cruds.billing.subscription import get_subscription_by_center
from edumarkaz_backend.app.cruds.utils.shared import get_education_center_by_id
from shared.database import get_db
from shared.enums import SortBy, UzbRegions, UserType
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.education_center import (
    EducationCenterCreate,
    EducationCenterUpdate,
    EducationCenterResponse, EducationCenterDetail, EducationCenterLocation, EducationCenterScoreResponse,
    EducationCenterBillingMode
)
from edumarkaz_backend.app.cruds import education_center as cruds
from typing import List, Optional

from edumarkaz_backend.app.schemas.teacher import TeacherResponse, TeacherWithImage
from shared.utils.security import get_current_user, get_user_or_404

router = APIRouter(prefix="/education_center", tags=["Education Centers"])

logger = logging.getLogger(__name__)

# routers/education_center.py

@router.post("/", response_model=EducationCenterResponse)
async def create_center(
    center_data: EducationCenterCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type == UserType.admin:
        logger.info(f"User {current_user.id} doesn't have credentials to create center")
        raise HTTPException(status_code=403, detail="Invalid credentials")

    center = await get_education_center_by_id(db, current_user.id)
    if center:
        logger.info(f"User {current_user.id} already exists")
        raise HTTPException(status_code=400, detail="User already exists")

    logger.info(f"Create education center {center_data}")
    return await cruds.create_education_center(db, center_data)


@router.get("../../app/routers/billing/{center_id}", response_model=EducationCenterBillingMode)
async def get_billing_mode(
    center_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    center = await cruds.get_education_center_by_id(db, center_id)
    if not center:
        raise HTTPException(status_code=404, detail="Center not found")

    data = {
        "id": center.id,
        "billing_mode": center.billing_mode,
    }

    if center.billing_mode.name == "subscription":
        sub = await get_subscription_by_center(db, center.id)
        data["subscription"] = sub

    return data


@router.get("/locations", response_model=List[EducationCenterLocation])
async def get_centers_locations(db: AsyncSession = Depends(get_db)):
    centers = await cruds.get_centers_locations(db)
    logger.info(f"Found {len(centers)} active centers with location data")
    for c in centers:
        logger.info(f"Center: {c.name}, Lat: {c.latitude}, Lon: {c.longitude}")
    return centers


@router.get("/with-scores", response_model=List[EducationCenterScoreResponse])
async def list_centers_by_score(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1),
    skip: int = Query(0, ge=0)
):
    centers_with_scores = await cruds.get_centers_with_scores(db)
    sorted_centers = sorted(centers_with_scores, key=lambda x: x[1], reverse=True)
    paginated_centers = [c[0] for c in sorted_centers[skip: skip + limit]]
    logger.info(f"Education Centers with scores: {paginated_centers}")
    return [{"id": center.id, "score": score} for center, score in paginated_centers]


@router.get("/{center_id}/score-details")
async def get_center_score_with_details(center_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await cruds.update_center_with_score(center_id, db)
    if not result:
        raise HTTPException(status_code=404, detail="Center not found")
    logger.info(f"Detailed score: {result}")
    return result


@router.get("/{center_id}/score", response_model=EducationCenterScoreResponse)
async def get_single_center_score(center_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await cruds.get_center_with_score(center_id, db)
    if not result:
        raise HTTPException(status_code=404, detail="Center not found")
    logger.info(f"Education Center with score: {result}")
    return {
        "id": result["center"].id,
        "score": result["score"]
    }


@router.put("/{center_id}", response_model=EducationCenterResponse)
async def update_center(
    center_id: UUID,
    center_data: EducationCenterUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if center_id != current_user.id:
        raise HTTPException(status_code=403, detail="Invalid credentials")

    logger.info(f"Update education center Raw data: {center_data}")
    center = await cruds.update_education_center(db, center_id, center_data)
    if not center:
        raise HTTPException(status_code=404, detail="Education center not found")
    return center


@router.delete("/{center_id}")
async def delete_center(
    center_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if center_id != current_user.id:
        raise HTTPException(status_code=403, detail="Invalid credentials")

    success = await cruds.delete_education_center(db, center_id)
    if not success:
        raise HTTPException(status_code=404, detail="Education center not found")
    return {"message": "Education center deleted"}


@router.get("/{center_id}", response_model=EducationCenterDetail)
async def get_center(center_id: UUID, db: AsyncSession = Depends(get_db)):
    center = await cruds.get_education_center_by_id(db, center_id)
    if not center:
        raise HTTPException(status_code=404, detail="Education center not found")
    logger.info(f"Education Center: {center}")
    return center


@router.get("/", response_model=List[EducationCenterResponse])
async def get_centers(
    search: str = None,
    sort_by: Optional[SortBy] = SortBy.rscore,
    region: Optional[UzbRegions] = Query(None, description="Filter by region"),
    min_rating: Optional[float] = None,
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"Get Education Centers:")
    return await cruds.get_all_education_centers(db=db, search=search, region=region, sort_by=sort_by, min_rating=min_rating, limit=limit, skip=skip)


@router.get("/{center_id}/teachers/detailed", response_model=List[TeacherResponse])
async def get_center_teachers(
    center_id: UUID,
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db)
):
    _ = await get_user_or_404(db, center_id)
    return await cruds.get_center_teachers(db, center_id, limit, skip)


@router.get("/{center_id}/teachers", response_model=List[TeacherWithImage])
async def get_center_teachers_detailed(
    center_id: UUID,
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db)
):
    return await cruds.get_center_teachers_with_images(db, center_id, limit, skip)

# --- Student Endpoints ---

@router.post("/{center_id}/students/{student_id}")
async def add_student_to_center(
    center_id: UUID,
    student_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != "admin" and current_user.id != center_id:
        raise HTTPException(status_code=403, detail="Not authorized to modify students for this center")

    success = await cruds.add_student_to_center(db, center_id, student_id)
    if not success:
        raise HTTPException(status_code=404, detail="Education center or student not found, or already added")
    return {"message": "Student added to education center"}


@router.delete("/{center_id}/students/{student_id}")
async def remove_student_from_center(
    center_id: UUID,
    student_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != "admin" and current_user.id != center_id:
        raise HTTPException(status_code=403, detail="Not authorized to remove students from this center")

    success = await cruds.remove_student_from_center(db, center_id, student_id)
    if not success:
        raise HTTPException(status_code=404, detail="Link not found")
    return {"message": "Student removed from education center"}


# --- Teacher Endpoints ---

@router.post("/{center_id}/teachers/{teacher_id}")
async def add_teacher_to_center(
    center_id: UUID,
    teacher_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != "admin" and current_user.id != center_id:
        raise HTTPException(status_code=403, detail="Not authorized to add teachers to this center")

    success = await cruds.add_teacher_to_center(db, center_id, teacher_id)
    if not success:
        raise HTTPException(status_code=404, detail="Education center or teacher not found, or already added")
    return {"message": "Teacher added to education center"}


@router.delete("/{center_id}/teachers/{teacher_id}")
async def remove_teacher_from_center(
    center_id: UUID,
    teacher_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != "admin" and current_user.id != center_id:
        raise HTTPException(status_code=403, detail="Not authorized to remove teachers from this center")

    success = await cruds.remove_teacher_from_center(db, center_id, teacher_id)
    if not success:
        raise HTTPException(status_code=404, detail="Link not found")
    return {"message": "Teacher removed from education center"}
