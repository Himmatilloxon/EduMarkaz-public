import uuid
from typing import Optional, List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.models.course import Course
from edumanage_backend.app.schemas.course import CourseCreate, CourseUpdate


class CourseCRUD:
    async def create(self, db: AsyncSession, obj_in: CourseCreate) -> Course:
        db_obj = Course(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get(self, db: AsyncSession, course_id: uuid.UUID) -> Optional[Course]:
        result = await db.execute(select(Course).where(Course.id == course_id))
        return result.scalar_one_or_none()

    async def get_multi(self, db: AsyncSession, *, skip: int = 0, limit: int = 50) -> List[Course]:
        result = await db.execute(
            select(Course)
            .offset(skip)
            .limit(limit)
            .order_by(Course.created_at.desc())
        )
        return result.scalars().all()

    async def get_by_teacher(self, db: AsyncSession, teacher_id: uuid.UUID, *, skip: int = 0, limit: int = 50) -> List[Course]:
        result = await db.execute(
            select(Course)
            .where(Course.teacher_id == teacher_id)
            .offset(skip)
            .limit(limit)
            .order_by(Course.created_at.desc())
        )
        return result.scalars().all()

    async def update(self, db: AsyncSession, db_obj: Course, obj_in: CourseUpdate) -> Course:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, course_id: uuid.UUID) -> bool:
        obj = await self.get(db, course_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


course_crud = CourseCRUD()


