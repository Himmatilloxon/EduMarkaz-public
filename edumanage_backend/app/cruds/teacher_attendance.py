import uuid
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from edumanage_backend.app.models.teacher_attendance import TeacherAttendance
from shared.enums import AttendanceStatus
from edumanage_backend.app.schemas.teacher_attendance import (
    TeacherAttendanceCreate, TeacherAttendanceUpdate
)


class TeacherAttendanceCRUD:
    async def get(self, db: AsyncSession, attendance_id: uuid.UUID) -> Optional[TeacherAttendance]:
        result = await db.execute(select(TeacherAttendance).where(TeacherAttendance.id == attendance_id))
        return result.scalars().first()

    async def get_multi(
        self, db: AsyncSession,
        session_id: Optional[uuid.UUID] = None,
        teacher_id: Optional[uuid.UUID] = None,
        skip: int = 0, limit: int = 20
    ) -> List[TeacherAttendance]:
        query = select(TeacherAttendance)
        if session_id:
            query = query.where(TeacherAttendance.session_id == session_id)
        if teacher_id:
            query = query.where(TeacherAttendance.teacher_id == teacher_id)
        result = await db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: TeacherAttendanceCreate) -> TeacherAttendance:
        obj = TeacherAttendance(
            id=uuid.uuid4(),
            session_id=obj_in.session_id,
            teacher_id=obj_in.teacher_id,
            status=AttendanceStatus(obj_in.status),
            note=obj_in.note,
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update(self, db: AsyncSession, db_obj: TeacherAttendance, obj_in: TeacherAttendanceUpdate) -> TeacherAttendance:
        update_data = obj_in.model_dump(exclude_unset=True)
        if "status" in update_data and update_data["status"]:
            update_data["status"] = AttendanceStatus(update_data["status"])
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, attendance_id: uuid.UUID) -> bool:
        obj = await self.get(db, attendance_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


teacher_attendance_crud = TeacherAttendanceCRUD()
