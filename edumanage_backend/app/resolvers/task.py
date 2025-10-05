import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.task import task_crud
from edumanage_backend.app.schemas.task import TaskCreate, TaskUpdate
from edumanage_backend.app.schema import (
    TaskType,
    TaskCreateInput,
    TaskUpdateInput,
    ErrorResponse,
    SuccessResponse,
    CourseLiteType,
    TeacherLiteType,
)


class TaskResolvers:
    @strawberry.field
    async def task(self, info, task_id: uuid.UUID) -> Optional[TaskType]:
        db: AsyncSession = info.context["db"]
        obj = await task_crud.get(db, task_id)
        if not obj:
            return None
        return TaskType(
            id=obj.id,
            title=obj.title,
            description=obj.description,
            due_date=obj.due_date,
            type=obj.type.value if obj.type else None,
            max_score=obj.max_score,
            task_link=obj.task_link,
            status=obj.status.value if obj.status else None,
            course_id=obj.course_id,
            teacher_id=obj.teacher_id,
            session_id=obj.session_id,
            quiz_id=obj.quiz_id,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            course=CourseLiteType(id=obj.course.id, title=obj.course.title) if obj.course else None,
            teacher=TeacherLiteType(id=obj.teacher.id, name=obj.teacher.name,
                                    surname=obj.teacher.surname) if obj.teacher else None,
            submissions_count=len(obj.submissions) if hasattr(obj, "submissions") else 0,
        )

    @strawberry.field
    async def tasks(
        self,
        info,
        course_id: Optional[uuid.UUID] = None,
        session_id: Optional[uuid.UUID] = None,
        page: int = 1,
        size: int = 20,
    ) -> List[TaskType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await task_crud.get_multi(db, course_id=course_id, session_id=session_id, skip=skip, limit=size)
        return [
            TaskType(
                id=obj.id,
                title=obj.title,
                description=obj.description,
                due_date=obj.due_date,
                type=obj.type.value if obj.type else None,
                max_score=obj.max_score,
                task_link=obj.task_link,
                status=obj.status.value if obj.status else None,
                course_id=obj.course_id,
                teacher_id=obj.teacher_id,
                session_id=obj.session_id,
                quiz_id=obj.quiz_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
                course=CourseLiteType(id=obj.course.id, title=obj.course.title) if obj.course else None,
                teacher=TeacherLiteType(id=obj.teacher.id, name=obj.teacher.name,
                                        surname=obj.teacher.surname) if obj.teacher else None,
                submissions_count=len(obj.submissions) if hasattr(obj, "submissions") else 0,
            )
            for obj in rows
        ]

    @strawberry.mutation
    async def create_task(self, info, input: TaskCreateInput) -> ErrorResponse | TaskType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")
        try:
            obj = await task_crud.create(db, TaskCreate(**vars(input)))
            return TaskType(
                id=obj.id,
                title=obj.title,
                description=obj.description,
                due_date=obj.due_date,
                type=obj.type.value if obj.type else None,
                max_score=obj.max_score,
                task_link=obj.task_link,
                status=obj.status.value if obj.status else None,
                course_id=obj.course_id,
                teacher_id=obj.teacher_id,
                session_id=obj.session_id,
                quiz_id=obj.quiz_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
                course=CourseLiteType(id=obj.course.id, title=obj.course.title) if obj.course else None,
                teacher=TeacherLiteType(id=obj.teacher.id, name=obj.teacher.name, surname=obj.teacher.surname) if obj.teacher else None,
                submissions_count=len(obj.submissions) if hasattr(obj, "submissions") else 0,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create task: {str(e)}")

    @strawberry.mutation
    async def update_task(self, info, task_id: uuid.UUID, input: TaskUpdateInput) -> ErrorResponse | TaskType:
        db: AsyncSession = info.context["db"]
        obj = await task_crud.get(db, task_id)
        if not obj:
            return ErrorResponse(success=False, message="Task not found")
        try:
            obj = await task_crud.update(db, obj, TaskUpdate(**{k: v for k, v in vars(input).items() if v is not None}))
            return TaskType(
                id=obj.id,
                title=obj.title,
                description=obj.description,
                due_date=obj.due_date,
                type=obj.type.value if obj.type else None,
                max_score=obj.max_score,
                task_link=obj.task_link,
                status=obj.status.value if obj.status else None,
                course_id=obj.course_id,
                teacher_id=obj.teacher_id,
                session_id=obj.session_id,
                quiz_id=obj.quiz_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
                course=CourseLiteType(id=obj.course.id, title=obj.course.title) if obj.course else None,
                teacher=TeacherLiteType(id=obj.teacher.id, name=obj.teacher.name, surname=obj.teacher.surname) if obj.teacher else None,
                submissions_count=len(obj.submissions) if hasattr(obj, "submissions") else 0,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update task: {str(e)}")

    @strawberry.mutation
    async def delete_task(self, info, task_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        ok = await task_crud.delete(db, task_id)
        if not ok:
            return ErrorResponse(success=False, message="Task not found or delete failed")
        return SuccessResponse(success=True, message="Task deleted")
