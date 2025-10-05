import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from edumanage_backend.app.models.schedule import Schedule
from shared.enums import ScheduleStatus, WeekDays
from edumanage_backend.app.schemas.schedule import (
    ScheduleCreate,
    ScheduleUpdate,
    ScheduleResponse,
    ScheduleWithRelations,
)


class ScheduleCRUD:
    async def get(self, db: AsyncSession, schedule_id: uuid.UUID) -> Optional[ScheduleWithRelations]:
        result = await db.execute(select(Schedule).where(Schedule.id == schedule_id))
        return result.scalars().first()

    async def get_multi(
        self,
        db: AsyncSession,
        group_id: Optional[uuid.UUID] = None,
        day_of_week: Optional[WeekDays] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[ScheduleResponse]:
        query = select(Schedule)
        if group_id:
            query = query.where(Schedule.group_id == group_id)
        if day_of_week:
            query = query.where(Schedule.day_of_week == day_of_week)

        result = await db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()

    async def get_by_day(
        self,
        db: AsyncSession,
        day_of_week: WeekDays,
        group_id: Optional[uuid.UUID] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[ScheduleResponse]:
        """
        Return schedules for a given day of the week,
        optionally filtered by group.
        """
        query = select(Schedule).where(Schedule.day_of_week == day_of_week)
        if group_id:
            query = query.where(Schedule.group_id == group_id)

        result = await db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()

    async def get_by_teacher(
        self, db: AsyncSession, teacher_id: uuid.UUID, skip: int = 0, limit: int = 20
    ) -> List[ScheduleResponse]:
        result = await db.execute(
            select(Schedule).where(Schedule.teacher_id == teacher_id).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def get_by_creator(
        self, db: AsyncSession, creator_id: uuid.UUID, skip: int = 0, limit: int = 20
    ) -> List[ScheduleResponse]:
        result = await db.execute(
            select(Schedule).where(Schedule.creator_id == creator_id).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: ScheduleCreate) -> ScheduleResponse:
        obj = Schedule(
            id=uuid.uuid4(),
            group_id=obj_in.group_id,
            day_of_week=WeekDays(obj_in.day_of_week),  # ensure enum
            start_time=obj_in.start_time,
            end_time=obj_in.end_time,
            status=ScheduleStatus.active,
            creator_id=obj_in.creator_id,
            teacher_id=obj_in.teacher_id,
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update(self, db: AsyncSession, db_obj: Schedule, obj_in: ScheduleUpdate) -> ScheduleResponse:
        update_data = obj_in.dict(exclude_unset=True)

        if "day_of_week" in update_data and update_data["day_of_week"]:
            update_data["day_of_week"] = WeekDays(update_data["day_of_week"])
        if "status" in update_data and update_data["status"]:
            update_data["status"] = ScheduleStatus(update_data["status"])

        for field, value in update_data.items():
            setattr(db_obj, field, value)

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, schedule_id: uuid.UUID) -> bool:
        obj = await self.get(db, schedule_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


schedule_crud = ScheduleCRUD()
