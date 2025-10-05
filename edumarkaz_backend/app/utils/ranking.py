from datetime import datetime, UTC, timezone
from math import log

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from shared.enums import CourseStatus
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.like import Like
from edumarkaz_backend.app.models.review import Review
from edumarkaz_backend.app.models.saved import Saved

from edumarkaz_backend.app.configs.score_config import center_max_score
from shared.app.models.auth.users import User


def calculate_course_score(
    likes: int,
    reviews_count: int,
    average_rating: float,
    views: int,
    shares: int,
    saves: int,
    created_at: datetime,
) -> float:
    # Ensure created_at is timezone-aware
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=UTC)

    days_since_created = (datetime.now(timezone.utc) - created_at).days
    decay = log(days_since_created + 1) * 2
    score = (
        (likes * 3)
        + (reviews_count * 4)
        + (average_rating * 5)
        + (views * 1)
        + (shares * 4)
        + (saves * 2)
        - decay
    )
    return round(score, 2)


async def get_courses_with_scores(db: AsyncSession):
    results = []

    # Get all active courses
    stmt = (
        select(Course)
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .where(Course.status == CourseStatus.active)
    )

    res = await db.execute(stmt)
    courses = res.scalars().all()

    for course in courses:
        # Count likes
        like_stmt = select(func.count()).select_from(Like).where(
            Like.target_id == course.id,
            Like.target_type == "course"
        )
        likes = (await db.execute(like_stmt)).scalar_one()

        # Get reviews
        review_stmt = select(Review).where(Review.reviewed_id == course.id)
        review_res = await db.execute(review_stmt)
        reviews = review_res.scalars().all()
        reviews_count = len(reviews)
        average_rating = (
            sum(r.rating for r in reviews) / reviews_count if reviews_count > 0 else 0
        )

        # Count saves
        save_stmt = select(func.count()).select_from(Saved).where(
            Saved.target_id == course.id,
            Saved.target_type == "course"
        )
        saves = (await db.execute(save_stmt)).scalar_one()

        # Convert share_count safely
        shares = int(str(course.share_count or 0))

        # Calculate score
        score = calculate_course_score(
            likes=likes,
            reviews_count=reviews_count,
            average_rating=average_rating,
            views=course.view_count or 0,
            shares=shares,
            saves=saves,
            created_at=datetime.fromisoformat(str(course.created_at)),
        )

        results.append((course, score))

    return results


def calculate_center_score(
    likes: int,
    reviews_count: int,
    average_rating: float,
    course_avg_rating: float,
    teacher_avg_rating: float,
    views: int,
    shares: int,
    saves: int,
    created_at: datetime,
    course_count: int,
    teacher_count: int,
    profile_score: int,
    verified_achievement_count: int,
    unverified_achievement_count: int
) -> float:
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=UTC)

    days_since_created = (datetime.now(timezone.utc) - created_at).days
    decay = min(10.0, log(days_since_created + 1) * 0.5)

    # ------------------------
    # ➕ Baseline boosting
    # ------------------------
    baseline_score = 0

    if reviews_count > 0:
        baseline_score += 2
    if course_count:
        baseline_score += 2
    if teacher_count:
        baseline_score += 2
    if profile_score:
        baseline_score += 2
    if likes > 0 or saves > 0:
        baseline_score += 1

    print(f"Baseline boost: {baseline_score}")
    print(f"Decay: {decay}")

    score = (
        (likes * 3)
        + (reviews_count * 4)
        + (average_rating * 5)
        + (course_avg_rating * 4)
        + (teacher_avg_rating * 4)
        + (views * 1)
        + (shares * 4)
        + (saves * 2)
        + (verified_achievement_count * 5)
        + (unverified_achievement_count * 3)
        - decay
    )

    normalized = (score / center_max_score) * 100
    score = max(0.0, min(100.0, normalized))

    return round(score, 2)

