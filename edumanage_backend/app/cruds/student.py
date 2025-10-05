import uuid
from typing import Optional, List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from edumanage_backend.app.models.student import Student
from edumanage_backend.app.schemas.student import StudentCreate, StudentUpdate


class StudentCRUD:
    async def create(self, db: AsyncSession, obj_in: StudentCreate) -> Student:
        db_obj = Student(
            id=obj_in.user_id,
            name=obj_in.name,
            surname=obj_in.surname,
            bio=obj_in.bio,
            latitude=obj_in.latitude,
            longitude=obj_in.longitude,
            is_local=obj_in.is_local,
            profile_image=obj_in.profile_image,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get(self, db: AsyncSession, student_id: uuid.UUID) -> Optional[Student]:
        result = await db.execute(
            select(Student)
            .where(Student.id == student_id)
            .options(selectinload(Student.education_centers))
        )
        return result.scalar_one_or_none()

    async def get_multi(self, db: AsyncSession, *, skip: int = 0, limit: int = 50) -> List[Student]:
        result = await db.execute(
            select(Student)
            .offset(skip)
            .limit(limit)
            .order_by(Student.created_at.desc())
        )
        return result.scalars().all()

    async def count(self, db: AsyncSession) -> int:
        result = await db.execute(select(func.count(Student.id)))
        return int(result.scalar() or 0)

    async def get_by_center(self, db: AsyncSession, center_id: uuid.UUID, *, skip: int = 0, limit: int = 50) -> List[Student]:
        from edumanage_backend.app.models.education_center import EducationCenter
        result = await db.execute(
            select(Student)
            .join(EducationCenter.students)
            .where(EducationCenter.id == center_id)
            .offset(skip)
            .limit(limit)
            .order_by(Student.created_at.desc())
        )
        return result.scalars().all()

    async def update(self, db: AsyncSession, db_obj: Student, obj_in: StudentUpdate) -> Student:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, student_id: uuid.UUID) -> bool:
        obj = await self.get(db, student_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


student_crud = StudentCRUD()


