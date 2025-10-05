from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy import and_, func, update
from edumarkaz_backend.app.cruds.course import update_course_average_rating
from edumarkaz_backend.app.models.review import Review, ReviewTargetType
from edumarkaz_backend.app.schemas.review import ReviewCreate, ReviewUpdate
from typing import Optional, Sequence
import uuid


async def create_review(db: AsyncSession, review: ReviewCreate, user_id: uuid.UUID) -> Review:
    query = select(Review).filter(
        and_(
            Review.reviewed_id == review.reviewed_id,
            Review.reviewed_type == review.reviewed_type,
            Review.user_id == user_id
        )
    )
    existing = await db.execute(query)
    if existing.scalar():
        raise ValueError("User has already reviewed this item")

    db_review = Review(**review.model_dump(), user_id=user_id)
    db.add(db_review)
    await db.commit()
    await db.refresh(db_review)

    await update_average_rating(db, review.reviewed_id, review.reviewed_type)

    review = await get_user_review(db, review.reviewed_type, review.reviewed_id, user_id)
    if not review:
        raise HTTPException(404, detail="Review not found")
    return review


async def get_review_by_id(db: AsyncSession, review_id: uuid.UUID) -> Optional[Review]:
    query = select(Review).filter(Review.id == review_id)
    existing = await db.execute(query)
    return existing.scalar_one_or_none()


async def get_reviews(
    db: AsyncSession,
    reviewed_id: uuid.UUID,
    reviewed_type: ReviewTargetType,
    limit: int = 5,
    offset: int = 0
) -> Sequence[Review]:
    query = select(Review).options(
        joinedload(Review.user)
    ).filter(
        Review.reviewed_id == reviewed_id,
        Review.reviewed_type == reviewed_type
    ).order_by(Review.created_at.desc()
    ).offset(offset).limit(limit)

    result = await db.execute(query)
    return result.scalars().all()


async def update_review(db: AsyncSession, review_id: uuid.UUID, user_id: uuid.UUID, data: ReviewUpdate) -> Optional[Review]:
    query = select(Review).options(selectinload(Review.user)).filter(Review.id == review_id, Review.user_id == user_id)
    result = await db.execute(query)
    review = result.scalar_one_or_none()
    if review:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(review, key, value)
        await db.commit()
        await db.refresh(review)

        await update_average_rating(db, review.reviewed_id, review.reviewed_type)

    return review


async def delete_review(db: AsyncSession, review_id: uuid.UUID, user_id: uuid.UUID, is_admin=False) -> bool:
    query = select(Review).filter(Review.id == review_id)
    if not is_admin:
        query = query.filter(Review.user_id == user_id)

    result = await db.execute(query)
    review = result.scalar_one_or_none()
    if review:
        reviewed_id = uuid.UUID(str(review.reviewed_id))
        reviewed_type = ReviewTargetType(review.reviewed_type)

        await db.delete(review)
        await db.commit()

        await update_average_rating(db, reviewed_id, reviewed_type)
        return True

    return False


async def update_average_rating(db: AsyncSession, reviewed_id: uuid.UUID, reviewed_type: ReviewTargetType):
    query = select(func.avg(Review.rating)).filter(
        Review.reviewed_id == reviewed_id,
        Review.reviewed_type == reviewed_type
    )
    result = await db.execute(query)
    avg = result.scalar()
    avg = round(avg, 2) if avg else 1

    if reviewed_type == ReviewTargetType.course:
        await update_course_average_rating(db, reviewed_id, avg)
    elif reviewed_type == ReviewTargetType.teacher:
        from edumarkaz_backend.app.models.teacher import Teacher
        await db.execute(
            update(Teacher).where(Teacher.id == reviewed_id).values(average_rating=avg)
        )
    elif reviewed_type == ReviewTargetType.center:
        from edumarkaz_backend.app.models.education_center import EducationCenter
        await db.execute(
            update(EducationCenter).where(EducationCenter.id == reviewed_id).values(average_rating=avg)
        )

    await db.commit()


async def get_user_review(
    db: AsyncSession,
    reviewed_type: ReviewTargetType,
    reviewed_id: uuid.UUID,
    user_id: uuid.UUID
) -> Optional[Review]:
    query = (
        select(Review)
        .options(selectinload(Review.user))  # <-- this is important
        .filter_by(
            reviewed_type=reviewed_type,
            reviewed_id=reviewed_id,
            user_id=user_id
        )
    )
    result = await db.execute(query)
    return result.scalar_one_or_none()


async def is_user_reviewed(
    db: AsyncSession,
    reviewed_type: ReviewTargetType,
    reviewed_id: uuid.UUID,
    user_id: uuid.UUID
) -> bool:
    query = select(Review).filter_by(
        reviewed_type=reviewed_type,
        reviewed_id=reviewed_id,
        user_id=user_id
    )
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None
