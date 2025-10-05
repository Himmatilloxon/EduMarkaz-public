import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.session import session_crud
from edumanage_backend.app.schemas.session import SessionCreate, SessionUpdate
from edumanage_backend.app.schema import (
    SessionType,
    SessionCreateInput,
    SessionUpdateInput,
    CourseLiteType,
    TeacherLiteType,
    TaskLiteType,
    ErrorResponse,
    SuccessResponse,
)


class SessionResolvers:
    @strawberry.field
    async def session(self, info, session_id: uuid.UUID) -> Optional[SessionType]:
        db: AsyncSession = info.context["db"]
        obj = await session_crud.get(db, session_id)
        if not obj:
            return None

        return SessionType(
            id=obj.id,
            description=getattr(obj, "description", None),
            start_time=obj.start_time,
            end_time=obj.end_time,
            location=getattr(obj, "location", None),
            notes=getattr(obj, "notes", None),
            course_id=obj.course_id,
            teacher_id=obj.teacher_id,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            course=CourseLiteType(id=obj.course.id, title=obj.course.title) if obj.course else None,
            teacher=TeacherLiteType(id=obj.teacher.id, name=obj.teacher.name, surname=obj.teacher.surname) if obj.teacher else None,
            tasks=[TaskLiteType(id=t.id, title=t.title) for t in getattr(obj, "tasks", [])],
        )

    @strawberry.field
    async def sessions(self, info, group_id: Optional[uuid.UUID] = None, page: int = 1, size: int = 20) -> List[SessionType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await session_crud.get_multi(db, group_id=group_id, skip=skip, limit=size)

        return [
            SessionType(
                id=o.id,
                description=getattr(o, "description", None),
                start_time=o.start_time,
                end_time=o.end_time,
                location=getattr(o, "location", None),
                notes=getattr(o, "notes", None),
                course_id=o.course_id,
                teacher_id=o.teacher_id,
                created_at=o.created_at,
                updated_at=o.updated_at,
                course=CourseLiteType(id=o.course.id, title=o.course.title) if o.course else None,
                teacher=TeacherLiteType(id=o.teacher.id, name=o.teacher.name, surname=o.teacher.surname) if o.teacher else None,
                tasks=[TaskLiteType(id=t.id, title=t.title) for t in getattr(o, "tasks", [])],
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_session(self, info, input: SessionCreateInput) -> ErrorResponse | SessionType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        try:
            obj = await session_crud.create(db, SessionCreate(**vars(input)))
            return SessionType(
                id=obj.id,
                description=getattr(obj, "description", None),
                start_time=obj.start_time,
                end_time=obj.end_time,
                location=getattr(obj, "location", None),
                notes=getattr(obj, "notes", None),
                course_id=obj.course_id,
                teacher_id=obj.teacher_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create session: {str(e)}")

    @strawberry.mutation
    async def update_session(self, info, session_id: uuid.UUID, input: SessionUpdateInput) -> ErrorResponse | SessionType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        obj = await session_crud.get(db, session_id)
        if not obj:
            return ErrorResponse(success=False, message="Session not found")

        try:
            obj = await session_crud.update(db, obj, SessionUpdate(**{k: v for k, v in vars(input).items() if v is not None}))
            return SessionType(
                id=obj.id,
                description=getattr(obj, "description", None),
                start_time=obj.start_time,
                end_time=obj.end_time,
                location=getattr(obj, "location", None),
                notes=getattr(obj, "notes", None),
                course_id=obj.course_id,
                teacher_id=obj.teacher_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update session: {str(e)}")

    @strawberry.mutation
    async def delete_session(self, info, session_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        ok = await session_crud.delete(db, session_id)
        if not ok:
            return ErrorResponse(success=False, message="Session not found or delete failed")
        return SuccessResponse(success=True, message="Session deleted")
