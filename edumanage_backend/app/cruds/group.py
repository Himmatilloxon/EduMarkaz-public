import uuid
from typing import Optional, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.models.group import Group
from edumanage_backend.app.schemas.group import GroupCreate, GroupUpdate


class GroupCRUD:
    async def create(self, db: AsyncSession, obj_in: GroupCreate) -> Group:
        db_obj = Group(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get(self, db: AsyncSession, group_id: uuid.UUID) -> Optional[Group]:
        result = await db.execute(select(Group).where(Group.id == group_id))
        return result.scalar_one_or_none()

    async def get_by_course(self, db: AsyncSession, course_id: uuid.UUID, *, skip: int = 0, limit: int = 50) -> List[Group]:
        result = await db.execute(
            select(Group)
            .where(Group.course_id == course_id)
            .offset(skip)
            .limit(limit)
            .order_by(Group.created_at.desc())
        )
        return result.scalars().all()

    async def update(self, db: AsyncSession, db_obj: Group, obj_in: GroupUpdate) -> Group:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, group_id: uuid.UUID) -> bool:
        obj = await self.get(db, group_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


group_crud = GroupCRUD()


