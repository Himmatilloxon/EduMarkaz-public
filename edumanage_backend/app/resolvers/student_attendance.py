import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.student_attendance import student_attendance_crud
from edumanage_backend.app.schemas.student_attendance import (
    StudentAttendanceCreate, StudentAttendanceUpdate
)
from edumanage_backend.app.schema import (
    ErrorResponse,
    SuccessResponse,
    StudentAttendanceType, StudentAttendanceCreateInput, StudentAttendanceUpdateInput,
)


class StudentAttendanceResolvers:
    @strawberry.field
    async def student_attendance(self, info, attendance_id: uuid.UUID) -> Optional[StudentAttendanceType]:
        db: AsyncSession = info.context["db"]
        obj = await student_attendance_crud.get(db, attendance_id)
        if not obj:
            return None
        return StudentAttendanceType(
            id=obj.id,
            session_id=obj.session_id,
            student_id=obj.student_id,
            status=obj.status.value,
            note=obj.note,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
        )

    @strawberry.field
    async def student_attendances(
        self, info, session_id: Optional[uuid.UUID] = None,
        student_id: Optional[uuid.UUID] = None,
        page: int = 1, size: int = 20
    ) -> List[StudentAttendanceType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await student_attendance_crud.get_multi(
            db, session_id=session_id, student_id=student_id, skip=skip, limit=size
        )
        return [
            StudentAttendanceType(
                id=o.id,
                session_id=o.session_id,
                student_id=o.student_id,
                status=o.status.value,
                note=o.note,
                created_at=o.created_at,
                updated_at=o.updated_at,
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_student_attendance(self, info, input: StudentAttendanceCreateInput) -> ErrorResponse | StudentAttendanceType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")
        try:
            obj = await student_attendance_crud.create(db, StudentAttendanceCreate(**vars(input)))
            return StudentAttendanceType(
                id=obj.id,
                session_id=obj.session_id,
                student_id=obj.student_id,
                status=obj.status.value,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create attendance: {str(e)}")

    @strawberry.mutation
    async def update_student_attendance(
        self, info, attendance_id: uuid.UUID, input: StudentAttendanceUpdateInput
    ) -> ErrorResponse | StudentAttendanceType:
        db: AsyncSession = info.context["db"]
        obj = await student_attendance_crud.get(db, attendance_id)
        if not obj:
            return ErrorResponse(success=False, message="Attendance not found")
        try:
            obj = await student_attendance_crud.update(db, obj, StudentAttendanceUpdate(**{k: v for k, v in vars(input).items() if v is not None}))
            return StudentAttendanceType(
                id=obj.id,
                session_id=obj.session_id,
                student_id=obj.student_id,
                status=obj.status.value,
                note=obj.note,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update attendance: {str(e)}")

    @strawberry.mutation
    async def delete_student_attendance(self, info, attendance_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        ok = await student_attendance_crud.delete(db, attendance_id)
        if not ok:
            return ErrorResponse(success=False, message="Attendance not found or delete failed")
        return SuccessResponse(success=True, message="Attendance deleted")
