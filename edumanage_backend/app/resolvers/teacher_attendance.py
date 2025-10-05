import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.teacher_attendance import teacher_attendance_crud
from edumanage_backend.app.schemas.teacher_attendance import (
    TeacherAttendanceCreate, TeacherAttendanceUpdate
)
from edumanage_backend.app.schema import (
    TeacherAttendanceType,
    TeacherAttendanceCreateInput,
    TeacherAttendanceUpdateInput,
    ErrorResponse,
    SuccessResponse,
    TeacherLiteType,
    SessionLiteType,
)


class TeacherAttendanceResolvers:
    @strawberry.field
    async def teacher_attendance(self, info, attendance_id: uuid.UUID) -> Optional[TeacherAttendanceType]:
        db: AsyncSession = info.context["db"]
        obj = await teacher_attendance_crud.get(db, attendance_id)
        if not obj:
            return None
        return TeacherAttendanceType(
            id=obj.id,
            session_id=obj.session_id,
            teacher_id=obj.teacher_id,
            status=obj.status.value,
            note=obj.note,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            teacher=TeacherLiteType(id=obj.teacher.id, name=obj.teacher.name, surname=obj.teacher.surname) if obj.teacher else None,
            session=SessionLiteType(id=obj.session.id, date=obj.session.date) if obj.session else None,
        )

    @strawberry.field
    async def teacher_attendances(
        self, info, session_id: Optional[uuid.UUID] = None,
        teacher_id: Optional[uuid.UUID] = None,
        page: int = 1, size: int = 20
    ) -> List[TeacherAttendanceType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await teacher_attendance_crud.get_multi(db, session_id=session_id, teacher_id=teacher_id, skip=skip, limit=size)
        return [
            TeacherAttendanceType(
                id=o.id,
                session_id=o.session_id,
                teacher_id=o.teacher_id,
                status=o.status.value,
                note=o.note,
                created_at=o.created_at,
                updated_at=o.updated_at,
                teacher=TeacherLiteType(id=o.teacher.id, name=o.teacher.name, surname=o.teacher.surname) if o.teacher else None,
                session=SessionLiteType(id=o.session.id, date=o.session.date) if o.session else None,
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_teacher_attendance(self, info, input: TeacherAttendanceCreateInput) -> ErrorResponse | TeacherAttendanceType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")
        try:
            obj = await teacher_attendance_crud.create(db, TeacherAttendanceCreate(**vars(input)))
            return TeacherAttendanceType(
                id=obj.id,
                session_id=obj.session_id,
                teacher_id=obj.teacher_id,
                status=obj.status.value,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create teacher attendance: {str(e)}")

    @strawberry.mutation
    async def update_teacher_attendance(
        self, info, attendance_id: uuid.UUID, input: TeacherAttendanceUpdateInput
    ) -> ErrorResponse | TeacherAttendanceType:
        db: AsyncSession = info.context["db"]
        obj = await teacher_attendance_crud.get(db, attendance_id)
        if not obj:
            return ErrorResponse(success=False, message="Attendance not found")
        try:
            obj = await teacher_attendance_crud.update(db, obj, TeacherAttendanceUpdate(**{k: v for k, v in vars(input).items() if v is not None}))
            return TeacherAttendanceType(
                id=obj.id,
                session_id=obj.session_id,
                teacher_id=obj.teacher_id,
                status=obj.status.value,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update teacher attendance: {str(e)}")

    @strawberry.mutation
    async def delete_teacher_attendance(self, info, attendance_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        ok = await teacher_attendance_crud.delete(db, attendance_id)
        if not ok:
            return ErrorResponse(success=False, message="Attendance not found or delete failed")
        return SuccessResponse(success=True, message="Teacher attendance deleted")
