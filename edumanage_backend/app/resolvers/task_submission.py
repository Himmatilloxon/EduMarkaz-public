import uuid
from typing import List, Optional
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.task_submission import task_submission_crud
from edumanage_backend.app.schemas.task_submission import TaskSubmissionCreate, TaskSubmissionUpdate
from edumanage_backend.app.schema import (
    TaskSubmissionType,
    TaskSubmissionCreateInput,
    TaskSubmissionUpdateInput,
    ErrorResponse,
    SuccessResponse,
    TaskLiteType,
    StudentLiteType,
)


class TaskSubmissionResolvers:
    @strawberry.field
    async def task_submission(self, info, submission_id: uuid.UUID) -> Optional[TaskSubmissionType]:
        db: AsyncSession = info.context["db"]
        obj = await task_submission_crud.get(db, submission_id)
        if not obj:
            return None
        return TaskSubmissionType(
            id=obj.id,
            submission_link=obj.submission_link,
            answer_text=obj.answer_text,
            score=obj.score,
            feedback=obj.feedback,
            is_latest=obj.is_latest,
            status=obj.status,
            task_id=obj.task_id,
            student_id=obj.student_id,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            task=TaskLiteType(id=obj.task.id, title=obj.task.title) if obj.task else None,
            student=StudentLiteType(id=obj.student.id, name=obj.student.name, surname=obj.student.surname) if obj.student else None,
        )

    @strawberry.field
    async def task_submissions(
        self,
        info,
        task_id: Optional[uuid.UUID] = None,
        student_id: Optional[uuid.UUID] = None,
        page: int = 1,
        size: int = 20,
    ) -> List[TaskSubmissionType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await task_submission_crud.get_multi(db, task_id=task_id, student_id=student_id, skip=skip, limit=size)
        return [
            TaskSubmissionType(
                id=o.id,
                submission_link=o.submission_link,
                answer_text=o.answer_text,
                score=o.score,
                feedback=o.feedback,
                is_latest=o.is_latest,
                status=o.status,
                task_id=o.task_id,
                student_id=o.student_id,
                created_at=o.created_at,
                updated_at=o.updated_at,
                task=TaskLiteType(id=o.task.id, title=o.task.title) if o.task else None,
                student=StudentLiteType(id=o.student.id, name=o.student.name, surname=o.student.surname) if o.student else None,
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_task_submission(self, info, input: TaskSubmissionCreateInput) -> ErrorResponse | TaskSubmissionType:
        db: AsyncSession = info.context["db"]
        try:
            obj = await task_submission_crud.create(db, TaskSubmissionCreate(**vars(input)))
            return TaskSubmissionType(
                id=obj.id,
                submission_link=obj.submission_link,
                answer_text=obj.answer_text,
                score=obj.score,
                feedback=obj.feedback,
                is_latest=obj.is_latest,
                status=obj.status,
                task_id=obj.task_id,
                student_id=obj.student_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create submission: {str(e)}")

    @strawberry.mutation
    async def update_task_submission(self, info, submission_id: uuid.UUID, input: TaskSubmissionUpdateInput) -> ErrorResponse | TaskSubmissionType:
        db: AsyncSession = info.context["db"]
        obj = await task_submission_crud.get(db, submission_id)
        if not obj:
            return ErrorResponse(success=False, message="Submission not found")
        try:
            obj = await task_submission_crud.update(db, obj, TaskSubmissionUpdate(**{k: v for k, v in vars(input).items() if v is not None}))
            return TaskSubmissionType(
                id=obj.id,
                submission_link=obj.submission_link,
                answer_text=obj.answer_text,
                score=obj.score,
                feedback=obj.feedback,
                is_latest=obj.is_latest,
                status=obj.status,
                task_id=obj.task_id,
                student_id=obj.student_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update submission: {str(e)}")

    @strawberry.mutation
    async def delete_task_submission(self, info, submission_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        ok = await task_submission_crud.delete(db, submission_id)
        if not ok:
            return ErrorResponse(success=False, message="Submission not found or delete failed")
        return SuccessResponse(success=True, message="Submission deleted")
