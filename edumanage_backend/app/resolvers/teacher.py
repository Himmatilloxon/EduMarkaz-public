import uuid
from typing import Optional, List
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.teacher import teacher_crud
from edumanage_backend.app.schemas.teacher import TeacherCreate, TeacherUpdate
from edumanage_backend.app.schema import (
    TeacherType,
    TeacherCreateInput,
    TeacherUpdateInput,
    UserLiteType,
    CourseLiteType,
    ErrorResponse,
    SuccessResponse,
)


class TeacherResolvers:
    @strawberry.field
    async def teacher(self, info, teacher_id: uuid.UUID) -> Optional[TeacherType]:
        db: AsyncSession = info.context["db"]
        obj = await teacher_crud.get(db, teacher_id)
        if not obj:
            return None

        return TeacherType(
            id=obj.id,
            name=obj.name,
            surname=obj.surname,
            specialization=obj.specialization.value,
            experience=obj.experience,
            bio=obj.bio,
            latitude=obj.latitude,
            longitude=obj.longitude,
            is_local=obj.is_local,
            profile_image=obj.profile_image,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
            user=UserLiteType(id=obj.user.id, username=obj.user.username) if obj.user else None,
            courses=[CourseLiteType(id=c.id, title=c.title) for c in getattr(obj, "courses", [])],
        )

    @strawberry.field
    async def teachers(self, info, page: int = 1, size: int = 20) -> List[TeacherType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await teacher_crud.get_multi(db, skip=skip, limit=size)

        return [
            TeacherType(
                id=o.id,
                name=o.name,
                surname=o.surname,
                specialization=o.specialization.value,
                experience=o.experience,
                bio=o.bio,
                latitude=o.latitude,
                longitude=o.longitude,
                is_local=o.is_local,
                profile_image=o.profile_image,
                created_at=o.created_at,
                updated_at=o.updated_at,
                user=UserLiteType(id=o.user.id, username=o.user.username) if o.user else None,
                courses=[CourseLiteType(id=c.id, title=c.title) for c in getattr(o, "courses", [])],
            )
            for o in rows
        ]

    @strawberry.field
    async def center_teachers(
        self, info, center_id: uuid.UUID, page: int = 1, size: int = 20
    ) -> List[TeacherType]:
        db: AsyncSession = info.context["db"]
        skip = (page - 1) * size
        rows = await teacher_crud.get_by_center(db, center_id, skip=skip, limit=size)

        return [
            TeacherType(
                id=o.id,
                name=o.name,
                surname=o.surname,
                specialization=o.specialization.value,
                experience=o.experience,
                bio=o.bio,
                latitude=o.latitude,
                longitude=o.longitude,
                is_local=o.is_local,
                profile_image=o.profile_image,
                created_at=o.created_at,
                updated_at=o.updated_at,
                user=UserLiteType(id=o.user.id, username=o.user.username) if o.user else None,
                courses=[CourseLiteType(id=c.id, title=c.title) for c in getattr(o, "courses", [])],
            )
            for o in rows
        ]

    @strawberry.mutation
    async def create_teacher(self, info, input: TeacherCreateInput) -> ErrorResponse | TeacherType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        try:
            obj = await teacher_crud.create(db, TeacherCreate(**input.__dict__))
            return TeacherType(
                id=obj.id,
                name=obj.name,
                surname=obj.surname,
                specialization=obj.specialization.value,
                experience=obj.experience,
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
            return ErrorResponse(success=False, message=f"Failed to create teacher: {str(e)}")

    @strawberry.mutation
    async def update_teacher(
        self, info, teacher_id: uuid.UUID, input: TeacherUpdateInput
    ) -> ErrorResponse | TeacherType:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        obj = await teacher_crud.get(db, teacher_id)
        if not obj:
            return ErrorResponse(success=False, message="Teacher not found")

        try:
            obj = await teacher_crud.update(
                db, obj, TeacherUpdate(**{k: v for k, v in input.__dict__.items() if v is not None})
            )
            return TeacherType(
                id=obj.id,
                name=obj.name,
                surname=obj.surname,
                specialization=obj.specialization.value,
                experience=obj.experience,
                bio=obj.bio,
                latitude=obj.latitude,
                longitude=obj.longitude,
                is_local=obj.is_local,
                profile_image=obj.profile_image,
                created_at=obj.created_at,
                updated_at=obj.updated_at,
                user=UserLiteType(id=obj.user.id, username=obj.user.username) if obj.user else None,
                courses=[CourseLiteType(id=c.id, title=c.title) for c in getattr(obj, "courses", [])],
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update teacher: {str(e)}")

    @strawberry.mutation
    async def delete_teacher(self, info, teacher_id: uuid.UUID) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user = info.context.get("current_user")
        if not current_user:
            return ErrorResponse(success=False, message="Authentication required")

        ok = await teacher_crud.delete(db, teacher_id)
        if not ok:
            return ErrorResponse(success=False, message="Teacher not found or delete failed")
        return SuccessResponse(success=True, message="Teacher deleted")
