import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from uuid import UUID

from shared.database import get_db
from shared.enums import EnrollmentStatus, UserType
from edumarkaz_backend.app.models.course_enrollment import CourseEnrollment
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.course_enrollment import CourseEnrollmentResponse, CourseEnrollmentCreate, CourseEnrollmentUpdate
from shared.utils.security import get_current_user
from edumarkaz_backend.app.cruds import course_enrollment as crud

router = APIRouter(prefix="/course-enrollments", tags=["Course Enrollments"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=CourseEnrollmentResponse)
async def apply_for_course(
    data: CourseEnrollmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    enrollment = await crud.create_enrollment(db, user_id=current_user.id, enrollment_data=data)
    logger.info(f"Created enrollment {enrollment.model_dump()}")

    return CourseEnrollmentResponse.from_orm_custom(enrollment)

@router.get("/", response_model=List[CourseEnrollmentResponse])
async def list_all_enrollments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    search: Optional[str] = Query(None),
    sort_order: Optional[str] = Query("asc", pattern="^(asc|desc)$"),
    status: Optional[EnrollmentStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100)
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Not authorized")

    results = await crud.get_all_enrollments(db, search, sort_order, status, skip, limit)
    logger.info(f"Found enrollments: {len(results)}")
    for enr in results:
        logger.info(f"Enrollment {enr.id}: {enr.status}, user = {enr.user_id}, course = {enr.course_id}")
    return [CourseEnrollmentResponse.from_orm_custom(enr) for enr in results]


@router.get("/my", response_model=List[CourseEnrollmentResponse])
async def list_my_enrollments(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    enrollments = await crud.get_enrollments_by_user(db, user_id=current_user.id)

    return [CourseEnrollmentResponse.from_orm_custom(enr) for enr in enrollments]


@router.get("/{enrollment_id}", response_model=CourseEnrollmentResponse)
async def get_enrollment(
    enrollment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    enrollment = await crud.get_enrollment_by_id(db, enrollment_id)
    if enrollment.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden")

    return CourseEnrollmentResponse.from_orm_custom(enrollment)

@router.put("/{enrollment_id}", response_model=CourseEnrollmentResponse)
async def update_course_enrollment(
    enrollment_id: UUID,
    update: CourseEnrollmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    enr = await db.execute(select(CourseEnrollment).where(CourseEnrollment.id == enrollment_id))
    enr = enr.scalar_one_or_none()
    if current_user.id != enr.user_id:
        logger.info(f"Enrolment {enrollment_id} not belong to {current_user.id}")
        raise HTTPException(status_code=403, detail="Forbidden")

    # Add permission checks if needed (e.g. only admins/centers can update)
    enrollment = await crud.update_enrollment(db, enrollment_id, update)

    return CourseEnrollmentResponse.from_orm_custom(enrollment)
