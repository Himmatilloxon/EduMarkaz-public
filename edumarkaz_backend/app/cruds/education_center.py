from typing import Optional, List, cast, Sequence

from fastapi import HTTPException
from sqlalchemy import func, select, and_, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import load_only, selectinload

from edumarkaz_backend.app.cruds.achievement import delete_achievement
from edumarkaz_backend.app.cruds.course import get_total_courses_by_creator, soft_delete_course
from edumarkaz_backend.app.cruds.file import delete_file
from edumarkaz_backend.app.cruds.student import get_student_by_id
from edumarkaz_backend.app.cruds.teacher import get_teacher
from edumarkaz_backend.app.utils.ranking import calculate_center_score
from shared.app.cruds.utils.user_helpers import user_short_response
from edumarkaz_backend.app.cruds.utils.shared import get_education_center_by_id
from shared.enums import UserStatus, SortBy, UzbRegions, AchievementStatus, LikeTargetType, SavedTargetType, \
    ReviewTargetType, CourseStatus
from edumarkaz_backend.app.models.billing_mods.commission import CommissionPayment
from edumarkaz_backend.app.models.billing_mods.subscription import Subscription
from edumarkaz_backend.app.models.student import Student
from edumarkaz_backend.app.models.teacher import Teacher
from shared.app.models.auth.users import User
from edumarkaz_backend.app.models.review import Review
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.like import Like
from edumarkaz_backend.app.models.achievement import Achievement
from edumarkaz_backend.app.models.education_center import EducationCenter
from edumarkaz_backend.app.models.saved import Saved
from edumarkaz_backend.app.schemas.education_center import EducationCenterCreate, EducationCenterUpdate
from shared.app.cruds.utils.create_user import create_user
from uuid import UUID

from edumarkaz_backend.app.schemas.teacher import TeacherWithImage
from shared.service.google_maps import reverse_geocode
from shared.utils.file_id_extractor import extract_file_id
from shared.utils.map_matching_util import match_uzb_region


# cruds/education_center.py

async def create_education_center(db: AsyncSession, center_data: EducationCenterCreate) -> EducationCenter:
    return await create_user(db, EducationCenter, center_data)


async def update_education_center(db: AsyncSession, center_id: UUID, center_data: EducationCenterUpdate) -> EducationCenter | None:
    center = await get_education_center_by_id(db, center_id)
    if not center:
        return None

    update_data = center_data.model_dump(exclude_unset=True)

    # Determine a region if needed
    region = update_data.get("region", center.region)
    if not region or region == UzbRegions.unknown:
        lat = update_data.get("latitude", center.latitude)
        lon = update_data.get("longitude", center.longitude)
        if lat and lon:
            geo = await reverse_geocode(db, float(lat), float(lon))
            if geo and "region" in geo:
                region = match_uzb_region(geo["region"], geo.get("city"))

    # Remove a region from the update_data to avoid conflict
    update_data.pop("region", None)

    for key, value in update_data.items():
        setattr(center, key, value)

    center.region = region
    center.updated_at = func.now()
    await db.commit()
    await db.refresh(center)
    return center


async def delete_education_center(db: AsyncSession, center_id: UUID):
    # 1. Load the center
    center = await get_education_center_by_id(db, center_id)
    if not center:
        return None

    # 2. Delete profile image if exists
    if center.profile_image:
        file_id = extract_file_id(center.profile_image)
        await delete_file(db, file_id)

    # 3. Delete courses linked to this center
    courses = await db.execute(select(Course).filter(Course.creator_id == center_id))
    for course in courses.scalars().all():
        await soft_delete_course(db, course=course)

    # 4. Delete achievements linked to this center
    achievements = await db.execute(select(Achievement).filter(Achievement.user_id == center_id))
    for ach in achievements.scalars().all():
        await delete_achievement(db, ach)  # assumes you have an achievement delete func

    # 5. Keep payment history but unlink center_id
    await db.execute(
        update(CommissionPayment)
        .where(CommissionPayment.center_id == center_id)
        .values(center_id=None)
    )

    await db.execute(
        update(Subscription)
        .where(Subscription.center_id == center_id)
        .values(center_id=None)
    )

    # 6. Delete the center itself
    await db.delete(center)

    await db.commit()
    return center


async def get_all_education_centers(
    db: AsyncSession,
    search: Optional[str] = None,
    sort_by: Optional[SortBy] = SortBy.rscore,
    region: Optional[UzbRegions] = None,
    min_rating: Optional[float] = None,
    limit: int = 10,
    skip: int = 0
) -> Sequence[EducationCenter] | list[EducationCenter]:
    stmt = (
        select(EducationCenter)
        .options(selectinload(EducationCenter.user))
        .join(User, EducationCenter.id == User.id)
        .filter(User.user_status == UserStatus.active)
    )

    if search:
        stmt = stmt.filter(EducationCenter.name.ilike(f"%{search}%"))

    if min_rating is not None:
        stmt = stmt.filter(EducationCenter.rating >= min_rating)

    result = await db.execute(stmt)
    centers = result.scalars().all()
    print(f"[search_centers] DB result count before region/sort/limit: {len(centers)}")

    # REGION FILTER (still done in Python as before)
    if region is not None and region != UzbRegions.all:
        centers = [c for c in centers if c.region == region]
        print(f"[search_centers] After region={region} filtering → {len(centers)} center(s)")

    # Sorting
    if sort_by == SortBy.rscore:
        centers.sort(key=lambda c: c.score or 0, reverse=True)

    final_centers = centers[skip: skip + limit]
    print(f"[search_centers] Final returned: {len(final_centers)} center(s) (skip={skip}, limit={limit})")

    return final_centers


async def get_center_teachers(db: AsyncSession, center_id: UUID, limit: int, skip: int):
    center = await get_education_center_by_id(db, center_id)
    if not center:
        return []
    return center.teachers[skip: skip + limit]


async def get_all_center_teachers(db: AsyncSession, center_id: UUID):
    center = await get_education_center_by_id(db, center_id)
    if not center:
        return []
    return center.teachers


async def get_center_teachers_with_images(db: AsyncSession, center_id: UUID, limit: int, skip: int) -> list[TeacherWithImage]:
    center = await get_education_center_by_id(db, center_id)
    if not center:
        raise HTTPException(status_code=404, detail="Education center not found")

    teachers_out = []
    for teacher in center.teachers[skip: skip + limit]:
        user = teacher.user
        user_out = await user_short_response(user, db)

        teacher_out = TeacherWithImage(
            id=teacher.id,
            name=teacher.name,
            surname=teacher.surname,
            average_rating=teacher.average_rating,
            user=user_out
        )
        teachers_out.append(teacher_out)

    return teachers_out


async def add_student_to_center(db: AsyncSession, center_id: UUID, student_id: UUID) -> bool:
    center = await get_education_center_by_id(db, center_id)
    student = await get_student_by_id(db, student_id)

    if not center or not student:
        return False

    center_students = cast(List[Student], center.students)

    if student in center_students:
        return False

    center_students.append(student)
    await db.commit()
    return True


async def remove_student_from_center(db: AsyncSession, center_id: UUID, student_id: UUID) -> bool:
    center = await get_education_center_by_id(db, center_id)
    student = await get_student_by_id(db, student_id)

    if not center or not student or student not in center.students:
        return False

    center_students = cast(List[Student], center.students)

    center_students.remove(student)
    await db.commit()
    return True


async def add_teacher_to_center(db: AsyncSession, center_id: UUID, teacher_id: UUID) -> bool:
    center = await get_education_center_by_id(db, center_id)
    teacher = await get_teacher(db, teacher_id)

    if not center or not teacher:
        return False

    center_teachers = cast(List[Teacher], center.teachers)

    if teacher in center_teachers:
        return False

    center_teachers.append(teacher)
    await db.commit()
    return True


async def remove_teacher_from_center(db: AsyncSession, center_id: UUID, teacher_id: UUID) -> bool:
    center = await get_education_center_by_id(db, center_id)
    teacher = await get_teacher(db, teacher_id)

    if not center or not teacher or teacher not in center.teachers:
        return False

    center_teachers = cast(List[Teacher], center.teachers)

    center_teachers.remove(teacher)
    await db.commit()
    return True


async def get_centers_locations(db: AsyncSession):
    stmt = (
        select(EducationCenter)
        .join(User, User.id == EducationCenter.id)
        .filter(
            and_(
                User.user_status == UserStatus.active,
                EducationCenter.latitude.isnot(None),
                EducationCenter.latitude != "",
                EducationCenter.longitude.isnot(None),
                EducationCenter.longitude != ""
            )
        )
        .options(
            load_only(
                EducationCenter.id,
                EducationCenter.name,
                EducationCenter.latitude,
                EducationCenter.longitude
            )
        )
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_center_with_score(center_id: UUID, db: AsyncSession):
    stmt = (
        select(EducationCenter)
        .join(User, EducationCenter.id == User.id)
        .filter(
            EducationCenter.id == center_id,
            User.user_status == UserStatus.active
        )
    )
    result = await db.execute(stmt)
    center = result.scalars().first()

    if not center:
        return None

    return {"center": center, "score": center.score}


async def get_centers_with_scores(db: AsyncSession):
    stmt = (
        select(EducationCenter)
        .join(User, EducationCenter.id == User.id)
        .filter(User.user_status == UserStatus.active)
    )
    result = await db.execute(stmt)
    centers = result.scalars().all()

    result_list = []
    for center in centers:
        score = {"center": center, "score": center.score}
        if score:
            result_list.append((score["center"], score["score"]))

    return result_list


async def update_center_with_score(center_id: UUID, db: AsyncSession):
    result = await db.execute(
        select(EducationCenter)
        .join(User, EducationCenter.id == User.id)
        .filter(EducationCenter.id == center_id, User.user_status == UserStatus.active)
    )
    center = result.scalar_one_or_none()
    if not center:
        return None

    # Center reviews
    review_result = await db.execute(
        select(Review)
        .join(Course, Review.reviewed_id == Course.id)
        .filter(
            Course.creator_id == center.id,
            Review.reviewed_type == ReviewTargetType.course
        )
    )
    reviews = review_result.scalars().all()
    reviews_count = len(reviews)
    average_rating = sum([r.rating for r in reviews]) / reviews_count if reviews_count > 0 else 0

    # Courses
    course_result = await db.execute(
        select(Course).filter_by(
            creator_id=center.id,
            status=CourseStatus.active
        )
    )
    courses = course_result.scalars().all()

    course_ratings = []
    total_views = 0
    total_shares = 0

    for course in courses:
        total_views += course.view_count or 0
        total_shares += course.share_count or 0

        rating_result = await db.execute(
            select(Review).filter_by(
                reviewed_id=course.id, reviewed_type=ReviewTargetType.course
            )
        )
        course_ratings.extend([r.rating for r in rating_result.scalars().all()])

    course_avg_rating = sum(course_ratings) / len(course_ratings) if course_ratings else 0

    # Teachers
    teacher_result = await db.execute(
        select(Teacher)
        .join(Teacher.education_centers)
        .join(Teacher.user)
        .filter(
            EducationCenter.id == center.id,
            User.user_status == UserStatus.active
        )
    )
    teachers = teacher_result.scalars().all()

    teacher_ratings = []
    for teacher in teachers:
        tr_result = await db.execute(
            select(Review).filter_by(
                reviewed_id=teacher.id, reviewed_type=ReviewTargetType.teacher
            )
        )
        teacher_ratings.extend([r.rating for r in tr_result.scalars().all()])
    teacher_avg_rating = sum(teacher_ratings) / len(teacher_ratings) if teacher_ratings else 0

    # Likes
    likes_result = await db.execute(
        select(func.count(Like.id))
        .join(Course, Like.target_id == Course.id)
        .filter(
            Like.target_type == LikeTargetType.course,
            Course.creator_id == center.id
        )
    )
    likes = likes_result.scalar()

    # Saves
    saves_result = await db.execute(
        select(func.count(Saved.id))
        .join(Course, Saved.target_id == Course.id)
        .filter(
            Saved.target_type == SavedTargetType.course,
            Course.creator_id == center.id
        )
    )
    saves = saves_result.scalar()

    # Achievements
    verified_achievement_count = await db.scalar(
        select(func.count()).select_from(Achievement).filter_by(status=AchievementStatus.verified)
    )
    unverified_achievement_count = await db.scalar(
        select(func.count()).select_from(Achievement).filter_by(status=AchievementStatus.unverified)
    )

    course_count = await get_total_courses_by_creator(db, center_id)
    teachers_list = await get_all_center_teachers(db, center_id)
    teacher_count = len(teachers_list)

    profile_score = sum(bool(field) for field in [
        center.name, center.description, center.region,
        center.email, center.website, center.telegram, center.instagram
    ])

    score = calculate_center_score(
        likes=likes,
        reviews_count=reviews_count,
        average_rating=average_rating,
        course_avg_rating=course_avg_rating,
        teacher_avg_rating=teacher_avg_rating,
        views=total_views,
        shares=total_shares,
        saves=saves,
        created_at=center.created_at,
        course_count=course_count,
        teacher_count=teacher_count,
        profile_score=profile_score,
        verified_achievement_count=verified_achievement_count,
        unverified_achievement_count=unverified_achievement_count
    )

    center.score = score
    await db.commit()

    return {
        "center_id": center_id,
        "score": score,
        "likes": likes,
        "reviews_count": reviews_count,
        "average_rating": average_rating,
        "course_avg_rating": course_avg_rating,
        "teacher_avg_rating": teacher_avg_rating,
        "views": total_views,
        "shares": total_shares,
        "saves": saves,
        "course_count": course_count,
        "teacher_count": teacher_count,
        "verified_achievement_count": verified_achievement_count,
        "unverified_achievement_count": unverified_achievement_count,
    }


async def update_centers_with_scores(db: AsyncSession):
    stmt = (
        select(EducationCenter)
        .join(User, EducationCenter.id == User.id)
        .filter(User.user_status == UserStatus.active)
    )
    result = await db.execute(stmt)
    centers = result.scalars().all()

    result = []

    for center in centers:
        scored = await update_center_with_score(UUID(str(center.id)), db)
        if scored:
            result.append((scored["center"], scored["score"]))

    return result
