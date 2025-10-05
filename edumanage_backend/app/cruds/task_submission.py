import uuid
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from edumanage_backend.app.models.task_submission import TaskSubmission
from edumanage_backend.app.schemas.task_submission import TaskSubmissionCreate, TaskSubmissionUpdate


class TaskSubmissionCRUD:
    async def get(self, db: AsyncSession, submission_id: uuid.UUID) -> Optional[TaskSubmission]:
        result = await db.execute(select(TaskSubmission).where(TaskSubmission.id == submission_id))
        return result.scalars().first()

    async def get_multi(
        self,
        db: AsyncSession,
        task_id: Optional[uuid.UUID] = None,
        student_id: Optional[uuid.UUID] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> List[TaskSubmission]:
        query = select(TaskSubmission)
        if task_id:
            query = query.where(TaskSubmission.task_id == task_id)
        if student_id:
            query = query.where(TaskSubmission.student_id == student_id)
        result = await db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()

    async def create(self, db: AsyncSession, obj_in: TaskSubmissionCreate) -> TaskSubmission:
        obj = TaskSubmission(
            id=uuid.uuid4(),
            task_id=obj_in.task_id,
            student_id=obj_in.student_id,
            submission_link=obj_in.submission_link,
            answer_text=obj_in.answer_text,
            score=obj_in.score,
            feedback=obj_in.feedback,
            status=obj_in.status,
            is_latest=obj_in.is_latest,
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update(self, db: AsyncSession, db_obj: TaskSubmission, obj_in: TaskSubmissionUpdate) -> TaskSubmission:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, submission_id: uuid.UUID) -> bool:
        obj = await self.get(db, submission_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True


task_submission_crud = TaskSubmissionCRUD()
