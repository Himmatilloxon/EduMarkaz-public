import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.student import student_crud
from edumanage_backend.app.schemas.student import StudentCreate, StudentUpdate
from edumanage_backend.app.schema import (
    StudentType,
    StudentCreateInput,
    StudentUpdateInput,
    UserLiteType,
    GroupLiteType,
    ErrorResponse,
    SuccessResponse,
)


class StudentResolvers:
    @strawberry.field
    async def student(self, info, student_id: uuid.UUID) -> Optional[StudentType]:
        db: AsyncSession = info.context["db"]
        obj = await student_crud.get(db, student_id)
        if not obj:
            return None

        return StudentType(
            id=obj.id,
            name=obj.name,
            surname=obj.surname,
            bio=obj.bio,
            latitude=obj.latitude,
            longitude=obj.longitude,
            is_local=obj.is_local,
            profile_image=obj.profile_image,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            user=UserLiteType(id=obj.user.id, username=obj.user.username) if obj.user else None,
            groups=[GroupLiteType(id=g.id, title=g.title) for g in getattr(obj, "groups", [])],
        )

    @strawberry.field
    async def students(self, info, page: int = 1, size: int = 20) -> List[StudentType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await student_crud.get_multi(db, skip=skip, limit=size)

        return [
            StudentType(
                id=o.id,
                name=o.name,
                surname=o.surname,
                bio=o.bio,
                latitude=o.latitude,
                longitude=o.longitude,
                is_local=o.is_local,
                profile_image=o.profile_image,
                created_at=o.created_at,
                updated_at=o.updated_at,
                user=UserLiteType(id=o.user.id, username=o.user.username) if o.user else None,
                groups=[GroupLiteType(id=g.id, title=g.title) for g in getattr(o, "groups", [])],
            )
            for o in rows
        ]

    @strawberry.field
    async def center_students(
        self, info, center_id: uuid.UUID, page: int = 1, size: int = 20
    ) -> List[StudentType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await student_crud.get_by_center(db, center_id, skip=skip, limit=size)

        return [
            StudentType(
                id=o.id,
                name=o.name,
                surname=o.surname,
                bio=o.bio,
                latitude=o.latitude,
                longitude=o.longitude,
                is_local=o.is_local,
                profile_image=o.profile_image,
                created_at=o.created_at,
                updated_at=o.updated_at,
                user=UserLiteType(id=o.user.id, username=o.user.username) if o.user else None,
                groups=[GroupLiteType(id=g.id, title=g.title) for g in getattr(o, "groups", [])],
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_student(self, info, input: StudentCreateInput) -> ErrorResponse | StudentType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        try:
            obj = await student_crud.create(db, StudentCreate(**input.__dict__))
            return StudentType(
                id=obj.id,
                name=obj.name,
                surname=obj.surname,
                bio=obj.bio,
                latitude=obj.latitude,
                longitude=obj.longitude,
                is_local=obj.is_local,
                profile_image=obj.profile_image,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
                user=UserLiteType(id=obj.user.id, username=obj.user.username) if obj.user else None,
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create student: {str(e)}")

    @strawberry.mutation
    async def update_student(
        self, info, student_id: uuid.UUID, input: StudentUpdateInput
    ) -> ErrorResponse | StudentType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        obj = await student_crud.get(db, student_id)
        if not obj:
            return ErrorResponse(success=False, message="Student not found")

        try:
            obj = await student_crud.update(
                db,
                obj,
                StudentUpdate(**{k: v for k, v in input.__dict__.items() if v is not None})
            )
            return StudentType(
                id=obj.id,
                name=obj.name,
                surname=obj.surname,
                bio=obj.bio,
                latitude=obj.latitude,
                longitude=obj.longitude,
                is_local=obj.is_local,
                profile_image=obj.profile_image,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
                user=UserLiteType(id=obj.user.id, username=obj.user.username) if obj.user else None,
                groups=[GroupLiteType(id=g.id, title=g.title) for g in getattr(obj, "groups", [])],
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update student: {str(e)}")

    @strawberry.mutation
    async def delete_student(self, info, student_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        ok = await student_crud.delete(db, student_id)
        if not ok:
            return ErrorResponse(success=False, message="Student not found or delete failed")
        return SuccessResponse(success=True, message="Student deleted")
