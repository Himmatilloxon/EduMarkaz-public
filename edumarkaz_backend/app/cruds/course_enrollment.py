from typing import Optional, List

from sqlalchemy import String, select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from uuid import UUID
from fastapi import HTTPException

from edumarkaz_backend.app.cruds.notification import notify_admins
from shared.enums import NotificationType, EnrollmentStatus
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.course_enrollment import CourseEnrollment
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.course_enrollment import CourseEnrollmentCreate, CourseEnrollmentUpdate
from edumarkaz_backend.app.schemas.notification import NotificationCreate


async def create_enrollment(db: AsyncSession, user_id: UUID, enrollment_data: CourseEnrollmentCreate):
    result = await db.execute(
        select(CourseEnrollment).filter_by(
            user_id=user_id,
            course_id=enrollment_data.course_id
        )
    )
    existing = result.scalars().first()

    if existing and existing.status in (EnrollmentStatus.pending, EnrollmentStatus.paid):
        raise HTTPException(status_code=400, detail="Already applied to this course.")

    enrollment = CourseEnrollment(
        user_id=user_id,
        course_id=enrollment_data.course_id,
        price=enrollment_data.price,
        discount=enrollment_data.discount,
        duration=enrollment_data.duration
    )
    db.add(enrollment)
    await db.commit()
    await db.refresh(enrollment)

    notif = NotificationCreate(
        sender_id=user_id,
        notification_type=NotificationType.course_enrollment
    )
    await notify_admins(db, notif)

    return enrollment


async def get_all_enrollments(
    db: AsyncSession,
    search: Optional[str],
    sort_order: str,
    status: Optional[EnrollmentStatus],
    skip: int,
    limit: int
) -> List[CourseEnrollment]:
    stmt = (
        select(CourseEnrollment)
        .options(
            joinedload(CourseEnrollment.user),
            joinedload(CourseEnrollment.course).options(
                selectinload(Course.grade_type_assocs),
                selectinload(Course.schedule_assocs),
                joinedload(Course.creator).selectinload(User.education_centers),
            )
        )
    )

    if status:
        stmt = stmt.filter(CourseEnrollment.status == status)

    if search:
        stmt = stmt.filter(
            or_(
                CourseEnrollment.course_id.cast(String).ilike(f"%{search}%"),
                CourseEnrollment.user_id.cast(String).ilike(f"%{search}%")
            )
        )

    if sort_order == "desc":
        stmt = stmt.order_by(CourseEnrollment.applied_at.desc())
    else:
        stmt = stmt.order_by(CourseEnrollment.applied_at.asc())

    stmt = stmt.offset(skip).limit(limit)

    result = await db.execute(stmt)
    return result.scalars().all()


async def get_enrollments_by_user(db: AsyncSession, user_id: UUID) -> List[CourseEnrollment]:
    stmt = (
        select(CourseEnrollment)
        .options(
            joinedload(CourseEnrollment.user),
            joinedload(CourseEnrollment.course).options(
                selectinload(Course.grade_type_assocs),
                selectinload(Course.schedule_assocs),
                joinedload(Course.creator).selectinload(User.education_centers),
            )
        )
        .filter(CourseEnrollment.user_id == user_id)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_enrollment_by_id(db: AsyncSession, enrollment_id: UUID) -> CourseEnrollment:
    stmt = (
        select(CourseEnrollment)
        .options(
            joinedload(CourseEnrollment.user),
            joinedload(CourseEnrollment.course).options(
                selectinload(Course.grade_type_assocs),
                selectinload(Course.schedule_assocs),
                joinedload(Course.creator).selectinload(User.education_centers),
            )
        )
        .filter(CourseEnrollment.id == enrollment_id)
    )
    result = await db.execute(stmt)
    enrollment = result.scalars().first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return enrollment


async def update_enrollment_status(
    db: AsyncSession,
    enrollment_id: UUID,
    new_status: EnrollmentStatus
) -> CourseEnrollment:
    enrollment = await get_enrollment_by_id(db, enrollment_id)
    enrollment.status = new_status
    await db.commit()
    await db.refresh(enrollment)
    return enrollment

async def delete_course_enrollment(
    db: AsyncSession,
    enrollment_id: UUID
) -> None:
    # Fetch the enrollment
    result = await db.execute(
        select(CourseEnrollment).where(CourseEnrollment.id == enrollment_id)
    )
    enrollment = result.scalar_one_or_none()

    if not enrollment:
        return


    # Remove the enrollment but keep payment
    await db.delete(enrollment)
    await db.commit()


async def update_enrollment(
    db: AsyncSession,
    enrollment_id: UUID,
    update_data: CourseEnrollmentUpdate
) -> CourseEnrollment:
    enrollment = await get_enrollment_by_id(db, enrollment_id)

    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(enrollment, field, value)

    await db.commit()
    await db.refresh(enrollment)
    return enrollment

