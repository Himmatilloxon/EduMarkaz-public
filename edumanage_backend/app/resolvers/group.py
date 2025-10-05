import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.group import group_crud
from edumanage_backend.app.schemas.group import GroupCreate, GroupUpdate
from edumanage_backend.app.schema import (
    GroupCreateInput,
    GroupUpdateInput,
    GroupType,
    CourseLiteType,
    StudentLiteType,
    ErrorResponse,
    SuccessResponse,
)


class GroupResolvers:
    @strawberry.field
    async def group(self, info, group_id: uuid.UUID) -> Optional[GroupType]:
        db: AsyncSession = info.context["db"]
        obj = await group_crud.get(db, group_id)
        if not obj:
            return None

        return GroupType(
            id=obj.id,
            title=obj.title,
            description=obj.description,
            status=obj.status.value,
            creator_id=obj.creator_id,
            course_id=obj.course_id,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            course=CourseLiteType(id=obj.course.id, title=obj.course.title) if obj.course else None,
            students=[
                StudentLiteType(id=s.id, name=s.name, surname=s.surname)
                for s in getattr(obj, "students", [])
            ],
        )

    @strawberry.field
    async def course_groups(
        self, info, course_id: uuid.UUID, page: int = 1, size: int = 20
    ) -> List[GroupType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await group_crud.get_by_course(db, course_id, skip=skip, limit=size)

        return [
            GroupType(
                id=o.id,
                title=o.title,
                description=o.description,
                status=o.status.value,
                creator_id=o.creator_id,
                course_id=o.course_id,
                created_at=o.created_at,
                updated_at=o.updated_at,
                course=CourseLiteType(id=o.course.id, title=o.course.title) if o.course else None,
                students=[
                    StudentLiteType(id=s.id, name=s.name, surname=s.surname)
                    for s in getattr(o, "students", [])
                ],
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_group(self, info, input: GroupCreateInput) -> ErrorResponse | GroupType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        try:
            obj = await group_crud.create(db, GroupCreate(**input.__dict__))
            return GroupType(
                id=obj.id,
                title=obj.title,
                description=obj.description,
                status=obj.status.value,
                creator_id=obj.creator_id,
                course_id=obj.course_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create group: {str(e)}")

    @strawberry.mutation
    async def update_group(
        self, info, group_id: uuid.UUID, input: GroupUpdateInput
    ) -> ErrorResponse | GroupType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        obj = await group_crud.get(db, group_id)
        if not obj:
            return ErrorResponse(success=False, message="Group not found")

        try:
            obj = await group_crud.update(
                db, obj, GroupUpdate(**{k: v for k, v in input.__dict__.items() if v is not None})
            )
            return GroupType(
                id=obj.id,
                title=obj.title,
                description=obj.description,
                status=obj.status.value,
                creator_id=obj.creator_id,
                course_id=obj.course_id,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
                course=CourseLiteType(id=obj.course.id, title=obj.course.title) if obj.course else None,
                students=[
                    StudentLiteType(id=s.id, name=s.name, surname=s.surname)
                    for s in getattr(obj, "students", [])
                ],
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update group: {str(e)}")

    @strawberry.mutation
    async def delete_group(self, info, group_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        ok = await group_crud.delete(db, group_id)
        if not ok:
            return ErrorResponse(success=False, message="Group not found or delete failed")
        return SuccessResponse(success=True, message="Group deleted")
