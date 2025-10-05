import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.course import course_crud
from edumanage_backend.app.schemas.course import CourseCreate, CourseUpdate
from edumanage_backend.app.schema import (
    CourseCreateInput,
    CourseUpdateInput,
    CourseType,
    TeacherLiteType,
    GroupLiteType,
    TaskLiteType,
    SessionLiteType,
    ErrorResponse,
    SuccessResponse,
)


class CourseResolvers:
    @strawberry.field
    async def course(self, info, course_id: uuid.UUID) -> Optional[CourseType]:
        db: AsyncSession = info.context["db"]
        current_user = info.context["current_user"]
        if not current_user:
            raise Exception("Authentication required")

        obj = await course_crud.get(db, course_id)
        if not obj:
            return None

        return CourseType(
            id=obj.id,
            title=obj.title,
            description=obj.description,
            category_type=obj.category_type.value,
            price=obj.price,
            discount=obj.discount,
            duration=obj.duration,
            start_date=obj.start_date,
            end_date=obj.end_date,
            region=obj.region.value,
            latitude=obj.latitude,
            longitude=obj.longitude,
            youtube_url=obj.youtube_url,
            status=obj.status.value,
            creator_id=obj.creator_id,
            teacher_id=obj.teacher_id,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            teacher=TeacherLiteType(
                id=obj.teacher.id,
                name=obj.teacher.name,
                surname=obj.teacher.surname,
            ) if obj.teacher else None,
            groups=[GroupLiteType(id=g.id, title=g.title) for g in getattr(obj, "groups", [])],
            tasks=[TaskLiteType(id=t.id, title=t.title) for t in getattr(obj, "tasks", [])],
            sessions=[SessionLiteType(id=s.id, title=s.title) for s in getattr(obj, "sessions", [])],
        )

    @strawberry.field
    async def courses(self, info, page: int = 1, size: int = 20) -> List[CourseType]:
        db: AsyncSession = info.context["db"]
        current_user = info.context["current_user"]
        if not current_user:
            raise Exception("Authentication required")

        skip = (page - 1) * size
        rows = await course_crud.get_multi(db, skip=skip, limit=size)

        return [
            CourseType(
                id=o.id,
                title=o.title,
                description=o.description,
                category_type=o.category_type.value,
                price=o.price,
                discount=o.discount,
                duration=o.duration,
                start_date=o.start_date,
                end_date=o.end_date,
                region=o.region.value,
                latitude=o.latitude,
                longitude=o.longitude,
                youtube_url=o.youtube_url,
                status=o.status.value,
                creator_id=o.creator_id,
                teacher_id=o.teacher_id,
                created_at=o.created_at,
                updated_at=o.updated_at,
                teacher=TeacherLiteType(
                    id=o.teacher.id,
                    name=o.teacher.name,
                    surname=o.teacher.surname,
                ) if o.teacher else None,
                groups=[GroupLiteType(id=g.id, title=g.title) for g in getattr(o, "groups", [])],
                tasks=[TaskLiteType(id=t.id, title=t.title) for t in getattr(o, "tasks", [])],
                sessions=[SessionLiteType(id=s.id, title=s.title) for s in getattr(o, "sessions", [])],
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_course(self, info, input: CourseCreateInput) -> ErrorResponse | CourseType:
        db: AsyncSession = info.context["db"]
        current_user = info.context["current_user"]
        if not current_user:
            raise Exception("Authentication required")

        try:
            obj = await course_crud.create(db, CourseCreate(**input.__dict__))
            return CourseType(
                id=obj.id,
                title=obj.title,
                description=obj.description,
                category_type=obj.category_type.value,
                price=obj.price,
                discount=obj.discount,
                duration=obj.duration,
                start_date=obj.start_date,
                end_date=obj.end_date,
                region=obj.region.value,
                latitude=obj.latitude,
                longitude=obj.longitude,
                youtube_url=obj.youtube_url,
                status=obj.status.value,
                creator_id=obj.creator_id,
                teacher_id=obj.teacher_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create course: {str(e)}")

    @strawberry.mutation
    async def update_course(self, info, course_id: uuid.UUID, input: CourseUpdateInput) -> ErrorResponse | CourseType:
        db: AsyncSession = info.context["db"]
        current_user = info.context["current_user"]
        if not current_user:
            raise Exception("Authentication required")

        obj = await course_crud.get(db, course_id)
        if not obj:
            return ErrorResponse(success=False, message="Course not found")
        try:
            obj = await course_crud.update(
                db,
                obj,
                CourseUpdate(**{k: v for k, v in input.__dict__.items() if v is not None})
            )
            return CourseType(
                id=obj.id,
                title=obj.title,
                description=obj.description,
                category_type=obj.category_type.value,
                price=obj.price,
                discount=obj.discount,
                duration=obj.duration,
                start_date=obj.start_date,
                end_date=obj.end_date,
                region=obj.region.value,
                latitude=obj.latitude,
                longitude=obj.longitude,
                youtube_url=obj.youtube_url,
                status=obj.status.value,
                creator_id=obj.creator_id,
                teacher_id=obj.teacher_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update course: {str(e)}")

    @strawberry.mutation
    async def delete_course(self, info, course_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user = info.context["current_user"]
        if not current_user:
            raise Exception("Authentication required")

        ok = await course_crud.delete(db, course_id)
        if not ok:
            return ErrorResponse(success=False, message="Course not found or delete failed")
        return SuccessResponse(success=True, message="Course deleted")
