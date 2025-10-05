import logging
from datetime import datetime, timedelta, UTC, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Body
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from edumarkaz_backend.app.utils.ranking import get_courses_with_scores
from shared.enums import UserType, CourseCategoryType, SortBy, UzbRegions
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.teacher import Teacher
from edumarkaz_backend.app.schemas.course import CourseCreate, CourseOut, CourseUpdate, BatchCourseStatsUpdate, CourseTeacherResponse, \
    CourseTeacherUpdate, CourseTeacherRemove
from edumarkaz_backend.app.cruds import course as course_crud
from shared.database import get_db
from edumarkaz_backend.app.schemas.teacher import CourseTeacherListResponse
from shared.utils.security import get_current_user, get_user_or_404
from typing import List, Optional
from uuid import UUID
from shared.app.models.auth.users import User

router = APIRouter(prefix="/courses", tags=["Courses"])
logger = logging.getLogger(__name__)

@router.get("/search", response_model=List[CourseOut])
async def search_courses(
    search: Optional[str] = Query(None, description="Search by title or description"),
    category_type: Optional[CourseCategoryType] = None,
    price_from: Optional[int] = None,
    price_to: Optional[int] = None,
    grade_from: Optional[int] = None,
    grade_to: Optional[int] = None,
    min_rating: Optional[float] = None,
    sort_by: Optional[SortBy] = SortBy.relevance,
    skip: int = 0,
    limit: int = 20,
    region: Optional[UzbRegions] = Query(None, description="Filter by region"),
    db: AsyncSession = Depends(get_db)
):
    logger.info("Searching for courses with filters")
    result = await course_crud.search_courses(
        db=db,
        search=search,
        category_type=category_type,
        price_from=price_from,
        price_to=price_to,
        grade_from=grade_from,
        grade_to=grade_to,
        min_rating=min_rating,
        sort_by=sort_by,
        skip=skip,
        limit=limit,
        region=region
    )

    return [CourseOut.from_orm_custom(course) for course in result]


@router.get("/popular", response_model=List[CourseOut])
async def get_popular_courses(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1),
    skip: int = Query(0, ge=0)
):
    logger.info("Fetching popular courses...")
    courses_with_scores = await get_courses_with_scores(db)
    sorted_courses = sorted(courses_with_scores, key=lambda x: x[1], reverse=True)

    paginated_courses = [c[0] for c in sorted_courses[skip: skip + limit]]
    logger.info(f"Found {len(paginated_courses)} popular courses")
    return [CourseOut.from_orm_custom(course) for course in paginated_courses]


@router.get("/trending", response_model=List[CourseOut])
async def get_trending_courses(
    db: AsyncSession = Depends(get_db),
    limit: int = Query(10, ge=1),
    skip: int = Query(0, ge=0)
):
    logger.info("Fetching trending courses...")
    recent_days = 3
    cutoff = datetime.now(timezone.utc) - timedelta(days=recent_days)

    courses_with_scores = await get_courses_with_scores(db)

    def is_recent(course_score_tuple):
        course = course_score_tuple[0]
        created_at = course.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=UTC)
        return created_at >= cutoff

    recent_courses = list(filter(is_recent, courses_with_scores))
    sorted_courses = sorted(recent_courses, key=lambda x: x[1], reverse=True)
    paginated_courses = [c[0] for c in sorted_courses[skip: skip + limit]]
    logger.info(f"Found {len(paginated_courses)} trending courses")
    return [CourseOut.from_orm_custom(course) for course in paginated_courses]


@router.get("/by-category", response_model=List[CourseOut])
async def get_courses_by_category(
    category_type: CourseCategoryType = Query(None, description="Category type"),
    limit: int = Query(20, ge=1, le=100),
    skip: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    results = await course_crud.get_courses_by_category_sorted_by_rating(
        db, category_type, limit, skip
    )
    logger.info(f"Found {len(results)} courses for category {category_type}")
    return [CourseOut.from_orm_custom(result) for result in results]


@router.get("/statistics")
async def get_course_statistics(db: AsyncSession = Depends(get_db)):
    return await course_crud.get_courses_statistics(db)


@router.get("/by-teacher/{teacher_id}", response_model=List[CourseOut])
async def list_courses_by_teacher(
    teacher_id: UUID,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    logger.info(f"Getting courses for teacher: {teacher_id}")
    _ = await get_user_or_404(db, teacher_id)
    courses = await course_crud.get_courses_by_teacher(db, teacher_id, skip, limit)
    logger.info(f"Found {len(courses)} courses for teacher: {teacher_id}")
    return [CourseOut.from_orm_custom(course) for course in courses]

@router.get("/by-creator/{creator_id}", response_model=List[CourseOut])
async def list_courses_by_creator(
        creator_id: UUID,
        skip: int = 0,
        limit: int = 20,
        db: AsyncSession = Depends(get_db)
        # current_user: User = Depends(get_current_user)
):
    # # Optional: enforce only admin or self can view
    # if current_user.id != creator_id and not current_user.user_type == UserType.admin:
    #     raise HTTPException(status_code=403, detail="Not authorized to view these courses")

    logger.info(f"Getting courses by creator {creator_id}")
    _ = await get_user_or_404(db, creator_id)
    courses = await course_crud.get_courses_by_creator(db, creator_id, skip, limit)
    logger.info(f"Found {len(courses)} courses for creator: {creator_id}")
    return [CourseOut.from_orm_custom(course) for course in courses]


@router.get("/admin/all", response_model=List[CourseOut])
async def admin_list_all_courses(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user.user_type == UserType.admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    logger.info("Admin fetching all courses")
    courses = await course_crud.get_all_courses_including_deleted(db, skip, limit)
    return [CourseOut.from_orm_custom(course) for course in courses]


@router.delete("/admin/hard-delete/{course_id}")
async def admin_hard_delete_course(
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user.user_type == UserType.admin:
        raise HTTPException(status_code=403, detail="Admin access required")

    course = await course_crud.get_course(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    logger.info(f"Admin hard deleting course {course_id}")
    await course_crud.hard_delete_course(db, course)
    return {"detail": "Course permanently deleted"}


@router.post("/{course_id}/view")
async def increment_course_view(course_id: UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"Incrementing view count for course {course_id}")
    course = await course_crud.get_course(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    await course_crud.increment_view_count(db, course_id)
    return {"message": "View count incremented"}


@router.post("/stats/batch")
async def batch_update_course_stats(data: BatchCourseStatsUpdate, db: AsyncSession = Depends(get_db)):
    logger.info("Batch updating course stats")
    await course_crud.batch_update_course_stats(db, data.updates)
    return {"message": "Course stats updated"}


@router.post("/", response_model=CourseOut)
async def create_course(
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw_body = await request.json()
    logger.info(f"Creating course: {raw_body}")

    # Now parse into your schema manually
    course = CourseCreate(**raw_body)
    # print(f"[Create course] >> {course}")
    # print("GRADE TYPE after validation:", course.grade_type, type(course.grade_type))

    course = await course_crud.create_course(db, course, creator_id=current_user.id)
    logger.info(f"Created course: {course}")
    return CourseOut.from_orm_custom(course)


@router.get("/{course_id}/teachers", response_model=CourseTeacherListResponse)
async def get_course_teachers(course_id: UUID, db: AsyncSession = Depends(get_db)):
    return await course_crud.get_teachers_by_course(db, course_id)


@router.get("/{course_id}", response_model=CourseOut)
async def read_course(course_id: UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"Fetching course {course_id}")
    course = await course_crud.get_course(db, course_id, increment_view=False)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return CourseOut.from_orm_custom(course)

@router.get("/", response_model=List[CourseOut])
async def list_courses(skip: int = 0, limit: int = 20, db: AsyncSession = Depends(get_db)):
    logger.info("Listing public courses")
    courses = await course_crud.get_courses(db, skip, limit)
    return [CourseOut.from_orm_custom(course) for course in courses]


@router.put("/{course_id}/teachers", response_model=CourseTeacherResponse)
async def update_teachers_for_course(
    course_id: UUID,
    payload: CourseTeacherUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = await db.execute(select(Course).where(Course.id == course_id))
    course = course.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if current_user.id != course.creator_id:
        raise HTTPException(status_code=403, detail="You are not the creator of this course")

    teachers = await db.execute(select(Teacher).where(Teacher.id.in_(payload.teacher_ids)))
    teachers = teachers.scalars().all()
    if len(teachers) != len(payload.teacher_ids):
        raise HTTPException(status_code=400, detail="Some teacher IDs are invalid")

    return await course_crud.update_course_teachers(db, course_id, payload.teacher_ids)

@router.delete("/{course_id}/teachers/removed", response_model=CourseTeacherResponse)
async def remove_selected_teachers(
    course_id: UUID,
    payload: CourseTeacherRemove = Body(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    course = await db.execute(select(Course).where(Course.id == course_id))
    course = course.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if current_user.id != course.creator_id:
        raise HTTPException(status_code=403, detail="You are not the creator of this course")

    return await course_crud.remove_selected_teachers_from_course(db, course_id, payload.teacher_ids)

@router.delete("/{course_id}/teachers")
async def remove_teachers_from_course(course_id: UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user),):
    course = await db.execute(select(Course).where(Course.id == course_id))
    course = course.scalars().first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    if current_user.id != course.creator_id:
        raise HTTPException(status_code=403, detail="You are not the creator of this course")

    return await course_crud.remove_all_teachers_from_course(db, course_id)


@router.put("/{course_id}", response_model=CourseOut)
async def update_course(
    course_id: UUID,
    update: CourseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"Updating course {course_id}")
    logger.info(f"Raw update: {update}")

    course = await course_crud.get_course(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to update this course")

    course = await course_crud.update_course(db, course, update)
    return CourseOut.from_orm_custom(course)

@router.delete("/{course_id}")
async def delete_course(
    course_id: UUID,
    hard: bool = Query(False, description="Set to true for hard delete"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"Deleting course {course_id}")
    course = await course_crud.get_course(db, course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to delete this course")

    if hard:
        if not current_user.user_type == UserType.admin:
            raise HTTPException(status_code=403, detail="Only admins can perform hard delete")
        await course_crud.hard_delete_course(db, course)
        return {"detail": "Course permanently deleted"}
    else:
        await course_crud.soft_delete_course(db, course)
        return {"detail": "Course deleted"}
