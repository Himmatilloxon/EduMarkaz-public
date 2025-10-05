import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from edumanage_backend.app.models.session import Session
from shared.enums import SessionStatus
from edumanage_backend.app.schemas.session import SessionCreate, SessionUpdate


class SessionCRUD:
    async def get(self, db: AsyncSession, session_id: uuid.UUID) -> Optional[Session]:
        result = await db.execute(select(Session).where(Session.id == session_id))
        return result.scalars().first()

    async def get_multi(
        self, db: AsyncSession, group_id: Optional[uuid.UUID] = None,
        skip: int = 0, limit: int = 20
    ) -> List[Session]:
        query = select(Session)
        if group_id:
            query = query.where(Session.group_id == group_id)
        result = await db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: SessionCreate) -> Session:
        obj = Session(
            id=uuid.uuid4(),
            schedule_id=obj_in.schedule_id,
            group_id=obj_in.group_id,
            teacher_id=obj_in.teacher_id,
            course_id=obj_in.course_id,
            date=obj_in.date,
            start_time=obj_in.start_time,
            end_time=obj_in.end_time,
            status=SessionStatus.planned,
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update(self, db: AsyncSession, db_obj: Session, obj_in: SessionUpdate) -> Session:
        update_data = obj_in.dict(exclude_unset=True)
        if "status" in update_data and update_data["status"]:
            update_data["status"] = SessionStatus(update_data["status"])
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, session_id: uuid.UUID) -> bool:
        obj = await self.get(db, session_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


session_crud = SessionCRUD()
