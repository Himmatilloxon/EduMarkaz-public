import logging

from fastapi import HTTPException
from sqlalchemy import select, update as sql_update, func, or_, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from edumarkaz_backend.app.cruds.file import delete_files_by_target
from shared.app.cruds.utils.user_helpers import user_short_response
from shared.enums import UzbRegions, FileTargetType, CourseCategoryType, SortBy, CourseGradeType
from edumarkaz_backend.app.models.associations import CourseGradeTypeAssociation, CourseWeekdayAssociation, course_teacher_association
from edumarkaz_backend.app.models.course import Course, CourseStatus
from edumarkaz_backend.app.models.education_center import EducationCenter
from edumarkaz_backend.app.models.teacher import Teacher
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.course import CourseCreate, CourseUpdate, CourseStatUpdate
from edumarkaz_backend.app.schemas.teacher import TeacherWithImage
from shared.service.google_maps import reverse_geocode
from shared.utils.map_matching_util import match_uzb_region

from typing import Optional, List
from uuid import UUID


logger = logging.getLogger(__name__)

async def create_course(db: AsyncSession, course_data: CourseCreate, creator_id: UUID) -> Course:
    logger.info("Creating course", extra={"creator_id": str(creator_id), "course_data": course_data.model_dump()})

    region = course_data.region
    if region is None or region == UzbRegions.unknown:
        if course_data.latitude and course_data.longitude:
            geo = await reverse_geocode(db, float(course_data.latitude), float(course_data.longitude))
            if geo and "region" in geo:
                region = match_uzb_region(geo["region"], geo.get("city"))
                logger.debug("Region matched from geocode", extra={"region": region})

    course_dict = course_data.model_dump()
    course_dict.pop("region", None)
    course_dict.pop("grade_type", None)
    course_dict.pop("schedule", None)

    db_course = Course(**course_dict, creator_id=creator_id, region=UzbRegions(region))
    db_course.grade_type_assocs = [CourseGradeTypeAssociation(grade_type=gt) for gt in course_data.grade_type]
    db_course.schedule_assocs = [CourseWeekdayAssociation(weekday=wd) for wd in course_data.schedule]

    db.add(db_course)
    await db.commit()
    await db.refresh(db_course)

    logger.info("Course created", extra={"course_id": str(db_course.id), "creator_id": str(creator_id)})
    return await get_course(db, db_course.id)


async def get_course(db: AsyncSession, course_id: UUID, increment_view: bool = False) -> Optional[Course]:
    result = await db.execute(
        select(Course)
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .filter(
            Course.id == course_id,
            Course.status != CourseStatus.deleted
        )
    )

    course = result.scalar_one_or_none()

    if course and increment_view:
        await increment_view_count(db, course_id)

    return course


async def get_courses(db: AsyncSession, skip: int = 0, limit: int = 20):
    result = await db.execute(
        select(Course)
        .filter(Course.status == CourseStatus.active)
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


async def update_course(db: AsyncSession, course: Course, update_data: CourseUpdate) -> Course:
    logger.info("Updating course", extra={"course_id": str(course.id), "update_data": update_data.model_dump(exclude_unset=True)})
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(course, field, value)
    await db.commit()
    await db.refresh(course)
    logger.info("Course updated", extra={"course_id": str(course.id)})
    return course


async def soft_delete_course(db: AsyncSession, course: Course) -> None:
    logger.info("Soft deleting course", extra={"course_id": str(course.id)})
    course.status = CourseStatus.deleted
    await db.commit()


async def hard_delete_course(db: AsyncSession, course: Course) -> None:
    if not course:
        logger.warning("Attempted hard delete on null course")
        return

    logger.info("Hard deleting course", extra={"course_id": str(course.id)})

    # file deletion
    await delete_files_by_target(db, course.id, FileTargetType.course)

    await db.delete(course)
    await db.commit()
    logger.info("Hard delete completed", extra={"course_id": str(course.id)})


async def get_courses_by_teacher(db: AsyncSession, teacher_id: UUID, skip: int = 0, limit: int = 20):
    result = await db.execute(
        select(Course)
        .join(course_teacher_association, Course.id == course_teacher_association.c.course_id)
        .filter(
            course_teacher_association.c.teacher_id == teacher_id,
            Course.status == CourseStatus.active
        )
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


async def get_courses_by_creator(db: AsyncSession, creator_id: UUID, skip: int = 0, limit: int = 20):
    result = await db.execute(
        select(Course)
        .filter(Course.creator_id == creator_id, Course.status != CourseStatus.deleted)
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


async def increment_view_count(db: AsyncSession, course_id: UUID) -> None:
    logger.debug("Incrementing view count", extra={"course_id": str(course_id)})
    await db.execute(
        sql_update(Course)
        .where(Course.id == course_id)
        .values(view_count=Course.view_count + 1)
    )
    await db.commit()



async def get_total_courses_by_creator(db: AsyncSession, creator_id: UUID) -> int:
    result = await db.execute(
        select(func.count(Course.id)).where(
            Course.creator_id == creator_id,
            Course.status != CourseStatus.deleted
        )
    )
    return result.scalar_one()

async def search_courses(
    db: AsyncSession,
    search: Optional[str] = None,
    category_type: Optional[CourseCategoryType] = None,
    price_from: Optional[int] = None,
    price_to: Optional[int] = None,
    grade_from: Optional[int] = None,
    grade_to: Optional[int] = None,
    min_rating: Optional[float] = None,
    sort_by: Optional[SortBy] = SortBy.relevance,
    skip: int = 0,
    limit: int = 20,
    region: Optional[UzbRegions] = None,
) -> List[Course]:
    def pad_grade(grade: int) -> str:
        return f"{grade:02d}"

    stmt = select(Course).options(
        joinedload(Course.creator).selectinload(User.education_centers),
        selectinload(Course.teachers),
        selectinload(Course.grade_type_assocs),
        selectinload(Course.schedule_assocs),
    ).filter(
        Course.status == CourseStatus.active
    ).select_from(Course).join(Course.grade_type_assocs).distinct()

    if search:
        stmt = stmt.filter(
            or_(
                Course.title.ilike(f"%{search}%"),
                Course.description.ilike(f"%{search}%")
            )
        )

    if category_type and category_type != CourseCategoryType.all:
        stmt = stmt.filter(
            or_(
                Course.category_type == CourseCategoryType.all,
                Course.category_type == category_type
            )
        )

    if price_from is not None:
        stmt = stmt.filter(Course.price >= price_from)
    if price_to is not None:
        stmt = stmt.filter(Course.price <= price_to)

    if grade_from is not None:
        from_value = CourseGradeType(pad_grade(grade_from)).value
        stmt = stmt.filter(
            Course.grade_type_assocs.any(
                or_(
                    CourseGradeTypeAssociation.grade_type == CourseGradeType.undefined.value,
                    CourseGradeTypeAssociation.grade_type >= from_value
                )
            )
        )

    if grade_to is not None:
        to_value = CourseGradeType(pad_grade(grade_to)).value
        stmt = stmt.filter(
            Course.grade_type_assocs.any(
                or_(
                    CourseGradeTypeAssociation.grade_type == CourseGradeType.undefined.value,
                    CourseGradeTypeAssociation.grade_type <= to_value
                )
            )
        )

    if min_rating is not None:
        stmt = stmt.filter(Course.average_rating >= min_rating)

    stmt = stmt.order_by(Course.id.desc())

    result = await db.execute(stmt)
    courses: List[Course] = result.scalars().all()

    # REGION FILTER
    if region is not None and region != UzbRegions.all:
        courses = [course for course in courses if course.region == region]

    # Sorting (after region filtering)
    if sort_by == SortBy.views:
        courses.sort(key=lambda c: c.view_count or 0, reverse=True)
    elif sort_by == SortBy.rating:
        courses.sort(key=lambda c: c.average_rating or 0, reverse=True)
    elif sort_by == SortBy.priceAsc:
        courses.sort(key=lambda c: c.price or 0)
    elif sort_by == SortBy.priceDesc:
        courses.sort(key=lambda c: c.price or 0, reverse=True)
    elif sort_by == SortBy.newest:
        courses.sort(key=lambda c: c.created_at, reverse=True)
    elif sort_by == SortBy.popularity:
        courses.sort(key=lambda c: ((c.view_count or 0), (c.average_rating or 0)), reverse=True)
    else:
        courses.sort(key=lambda c: ((c.view_count or 0), c.created_at), reverse=True)

    return courses[skip: skip + limit]


async def get_courses_statistics(db: AsyncSession):
    # Total number of courses
    total_courses_query = await db.execute(select(func.count()).select_from(Course))
    total_courses = total_courses_query.scalar_one()

    # Total courses per region
    region_totals_query = await db.execute(
        select(Course.region, func.count(Course.id)).group_by(Course.region)
    )
    region_totals = {region.value: count for region, count in region_totals_query.all()}

    # Grouped by (region, category)
    grouped_query = await db.execute(
        select(Course.region, Course.category_type, func.count(Course.id))
        .group_by(Course.region, Course.category_type)
    )

    # Initialize full structure
    by_region = {}
    for region in UzbRegions:
        region_str = region.value
        by_region[region_str] = {
            "total": region_totals.get(region_str, 0),
            "category_counts": {
                category.value: 0 for category in CourseCategoryType
            }
        }

    # Fill actual values
    for region, category, count in grouped_query.all():
        region_str = region.value
        category_str = category.value
        by_region[region_str]["category_counts"][category_str] = count

    return {
        "total_courses": total_courses,
        "by_region": by_region
    }


# For admin
async def get_all_courses_including_deleted(
    db: AsyncSession, skip: int = 0, limit: int = 20
):
    result = await db.execute(
        select(Course)
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .offset(skip)
        .limit(limit)
    )

    return result.scalars().all()


async def batch_update_course_stats(db: AsyncSession, updates: list[CourseStatUpdate]):
    for item in updates:
        update_data = {}

        if item.views:
            update_data[Course.view_count.key] = Course.view_count + item.views
        if item.shares:
            update_data[Course.share_count.key] = Course.share_count + item.shares

        if update_data:
            stmt = (
                update(Course)
                .where(Course.id == item.course_id)
                .values(**update_data)
            )
            await db.execute(stmt)

    await db.commit()


async def update_course_average_rating(db: AsyncSession, course_id: UUID, avg: float):
    from edumarkaz_backend.app.cruds.education_center import update_center_with_score

    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        return

    course.average_rating = round(avg, 2)

    center_rating_result = await db.execute(
        select(func.avg(Course.average_rating)).where(
            Course.creator_id == course.creator_id,
            Course.status == CourseStatus.active
        )
    )
    center_rating = round(center_rating_result.scalar() or 1.0, 2)

    center_result = await db.execute(
        select(EducationCenter).where(EducationCenter.id == course.creator_id)
    )
    center = center_result.scalar_one_or_none()
    if center:
        center.rating = center_rating

    await db.commit()
    await update_center_with_score(UUID(str(course.creator_id)), db)


async def update_course_teachers(db: AsyncSession, course_id: UUID, teacher_ids: list[UUID]):
    course_result = await db.execute(select(Course).where(Course.id == course_id))
    course = course_result.scalar_one_or_none()

    teachers_result = await db.execute(
        select(Teacher).where(Teacher.id.in_(teacher_ids))
    )
    teachers = teachers_result.scalars().all()

    course.teachers = teachers
    await db.commit()
    await db.refresh(course)

    return {
        "course_id": course.id,
        "teacher_ids": [t.id for t in course.teachers]
    }


async def remove_all_teachers_from_course(db: AsyncSession, course_id: UUID):
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    course.teachers = []
    await db.commit()
    return {"message": "All teachers removed from course"}


async def remove_selected_teachers_from_course(db: AsyncSession, course_id: UUID, teacher_ids: list[UUID]):
    result = await db.execute(select(Course).where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    current_teacher_ids = {str(t.id) for t in course.teachers}
    teacher_ids_to_remove = set(str(tid) for tid in teacher_ids)

    if not teacher_ids_to_remove.issubset(current_teacher_ids):
        raise HTTPException(status_code=400, detail="Some teachers are not assigned to this course")

    course.teachers = [t for t in course.teachers if str(t.id) not in teacher_ids_to_remove]

    await db.commit()
    await db.refresh(course)

    return {
        "course_id": course.id,
        "teacher_ids": [t.id for t in course.teachers]
    }


async def get_teachers_by_course(db: AsyncSession, course_id: UUID):
    result = await db.execute(
        select(Course)
        .options(
            selectinload(Course.teachers).selectinload(Teacher.user)
        )
        .where(Course.id == course_id))
    course = result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    teachers_out = []
    for teacher in course.teachers:
        user = teacher.user
        user_out = await user_short_response(user, db)

        teacher_out = TeacherWithImage.model_validate({
            **teacher.__dict__,
            "user": user_out
        })
        teachers_out.append(teacher_out)

    return {
        "course_id": course.id,
        "teachers": teachers_out
    }


async def get_courses_by_category_sorted_by_rating(
    db: AsyncSession,
    category_type: CourseCategoryType,
    limit: int = 20,
    offset: int = 0
) -> List[Course]:
    stmt = (
        select(Course)
        .where(Course.category_type == category_type)
        .order_by(Course.average_rating.desc())
        .offset(offset)
        .limit(limit)
        .options(
            joinedload(Course.creator).selectinload(User.education_centers),
            selectinload(Course.teachers),
            selectinload(Course.grade_type_assocs),
            selectinload(Course.schedule_assocs),
        )
        .filter(
            Course.status != CourseStatus.deleted
        )
    )
    result = await db.execute(stmt)
    return result.scalars().all()
