import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from edumanage_backend.app.models.task import Task
from edumanage_backend.app.schemas.task import TaskCreate, TaskUpdate


class TaskCRUD:
    async def get(self, db: AsyncSession, task_id: uuid.UUID) -> Optional[Task]:
        result = await db.execute(select(Task).where(Task.id == task_id))
        return result.scalars().first()

    async def get_multi(
        self,
        db: AsyncSession,
        course_id: Optional[uuid.UUID] = None,
        session_id: Optional[uuid.UUID] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[Task]:
        query = select(Task)
        if course_id:
            query = query.where(Task.course_id == course_id)
        if session_id:
            query = query.where(Task.session_id == session_id)
        result = await db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: TaskCreate) -> Task:
        obj = Task(
            id=uuid.uuid4(),
            title=obj_in.title,
            description=obj_in.description,
            due_date=obj_in.due_date,
            type=obj_in.type,
            max_score=obj_in.max_score,
            task_link=obj_in.task_link,
            status=obj_in.status,
            course_id=obj_in.course_id,
            teacher_id=obj_in.teacher_id,
            session_id=obj_in.session_id,
            quiz_id=obj_in.quiz_id,
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update(self, db: AsyncSession, db_obj: Task, obj_in: TaskUpdate) -> Task:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, task_id: uuid.UUID) -> bool:
        obj = await self.get(db, task_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


task_crud = TaskCRUD()
