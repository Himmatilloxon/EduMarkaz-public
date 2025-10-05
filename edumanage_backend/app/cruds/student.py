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

    # Other CRUD methods omitted for brevity.


student_crud = StudentCRUD()


