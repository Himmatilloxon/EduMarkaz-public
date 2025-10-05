import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.schedule import schedule_crud
from edumanage_backend.app.schemas.schedule import ScheduleCreate, ScheduleUpdate
from edumanage_backend.app.schema import (
    GroupLiteType,
    TeacherLiteType,
    UserLiteType,
    SessionLiteType,
    ScheduleType,
    ScheduleCreateInput,
    ScheduleUpdateInput,
    ErrorResponse,
    SuccessResponse,
)


class ScheduleResolvers:
    @strawberry.field
    async def schedule(self, info, schedule_id: uuid.UUID) -> Optional[ScheduleType]:
        db: AsyncSession = info.context["db"]
        obj = await schedule_crud.get(db, schedule_id)
        if not obj:
            return None

        return ScheduleType(
            id=obj.id,
            day_of_week=obj.day_of_week.value,
            start_time=str(obj.start_time),
            end_time=str(obj.end_time),
            status=obj.status.value,
            creator_id=obj.creator_id,
            teacher_id=obj.teacher_id,
            group_id=obj.group_id,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            teacher=TeacherLiteType(
                id=obj.teacher.id,
                name=obj.teacher.name,
                surname=obj.teacher.surname
            ) if obj.teacher else None,
            creator=UserLiteType(
                id=obj.creator.id,
                username=obj.creator.username
            ) if obj.creator else None,
            group=GroupLiteType(
                id=obj.group.id,
                title=obj.group.title
            ) if obj.group else None,
            sessions=[SessionLiteType(id=s.id, title=s.title) for s in getattr(obj, "sessions", [])],
        )

    @strawberry.field
    async def schedules(
        self, info, group_id: Optional[uuid.UUID] = None, page: int = 1, size: int = 20
    ) -> List[ScheduleType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await schedule_crud.get_multi(db, group_id=group_id, skip=skip, limit=size)

        return [
            ScheduleType(
                id=o.id,
                day_of_week=o.day_of_week.value,
                start_time=str(o.start_time),
                end_time=str(o.end_time),
                status=o.status.value,
                creator_id=o.creator_id,
                teacher_id=o.teacher_id,
                group_id=o.group_id,
                created_at=o.created_at,
                updated_at=o.updated_at,
                teacher=TeacherLiteType(
                    id=o.teacher.id,
                    name=o.teacher.name,
                    surname=o.teacher.surname
                ) if o.teacher else None,
                creator=UserLiteType(
                    id=o.creator.id,
                    username=o.creator.username
                ) if o.creator else None,
                group=GroupLiteType(
                    id=o.group.id,
                    title=o.group.title
                ) if o.group else None,
                sessions=[SessionLiteType(id=s.id, title=s.title) for s in getattr(o, "sessions", [])],
            )
            for o in rows
        ]

    @strawberry.field
    async def schedules_by_day(
        self, info, day_of_week: str, group_id: Optional[uuid.UUID] = None, page: int = 1, size: int = 20
    ) -> List[ScheduleType]:
        """
        Return schedules for a specific day of the week, optionally filtered by group.
        """
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await schedule_crud.get_by_day(db, day_of_week=day_of_week, group_id=group_id, skip=skip, limit=size)

        return [
            ScheduleType(
                id=o.id,
                day_of_week=o.day_of_week.value,
                start_time=str(o.start_time),
                end_time=str(o.end_time),
                status=o.status.value,
                creator_id=o.creator_id,
                teacher_id=o.teacher_id,
                group_id=o.group_id,
                created_at=o.created_at,
                updated_at=o.updated_at,
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_schedule(self, info, input: ScheduleCreateInput) -> ErrorResponse | ScheduleType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        try:
            obj = await schedule_crud.create(
                db, ScheduleCreate(**vars(input), creator_id=current_user.id)
            )
            return ScheduleType(
                id=obj.id,
                day_of_week=obj.day_of_week.value,
                start_time=str(obj.start_time),
                end_time=str(obj.end_time),
                status=obj.status.value,
                creator_id=obj.creator_id,
                teacher_id=obj.teacher_id,
                group_id=obj.group_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create schedule: {str(e)}")

    @strawberry.mutation
    async def update_schedule(
        self, info, schedule_id: uuid.UUID, input: ScheduleUpdateInput
    ) -> ErrorResponse | ScheduleType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        obj = await schedule_crud.get(db, schedule_id)
        if not obj:
            return ErrorResponse(success=False, message="Schedule not found")

        try:
            obj = await schedule_crud.update(
                db, obj, ScheduleUpdate(**{k: v for k, v in vars(input).items() if v is not None})
            )
            return ScheduleType(
                id=obj.id,
                day_of_week=obj.day_of_week.value,
                start_time=str(obj.start_time),
                end_time=str(obj.end_time),
                status=obj.status.value,
                creator_id=obj.creator_id,
                teacher_id=obj.teacher_id,
                group_id=obj.group_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update schedule: {str(e)}")

    @strawberry.mutation
    async def delete_schedule(self, info, schedule_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        ok = await schedule_crud.delete(db, schedule_id)
        if not ok:
            return ErrorResponse(success=False, message="Schedule not found or delete failed")
        return SuccessResponse(success=True, message="Schedule deleted")
