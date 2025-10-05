import uuid
from typing import Optional
import strawberry
from sqlalchemy.ext.asyncio import AsyncSession

from edumanage_backend.app.cruds.education_center import education_center
from shared.enums import UzbRegions
from shared.app.models.auth.users import User
from edumanage_backend.app.schemas.education_center import (
    EducationCenterCreate,
    EducationCenterUpdate
)
from edumanage_backend.app.schema import (
    EducationCenterType,
    EducationCenterListType,
    EducationCenterCreateInput,
    EducationCenterUpdateInput,
    TeacherLiteType,
    StudentLiteType,
    CourseLiteType,
    SuccessResponse,
    ErrorResponse,
    PaginationInfo
)


class EducationCenterResolvers:
    """GraphQL resolvers for EducationCenter"""

    @strawberry.field
    async def education_center(
        self,
        info,
        center_id: uuid.UUID
    ) -> Optional[EducationCenterType]:
        db: AsyncSession = info.context["db"]

        try:
            center = await education_center.get(db, center_id)
            if not center:
                return None

            stats = await education_center.get_center_stats(db, center_id)

            return EducationCenterType(
                id=center.id,
                name=center.name,
                description=center.description,
                address=center.address,
                latitude=center.latitude,
                longitude=center.longitude,
                email=center.email,
                website=center.website,
                instagram=center.instagram,
                telegram=center.telegram,
                region=center.region.value,
                radius=center.radius,
                profile_image=center.profile_image,
                created_at=center.created_at,
                updated_at=center.updated_at,
                teachers_count=stats.get("teachers_count"),
                students_count=stats.get("students_count"),
                courses_count=stats.get("courses_count"),
                # new: lite references
                teachers=[TeacherLiteType(id=t.id, name=t.name, surname=t.surname) for t in getattr(center, "teachers", [])],
                students=[StudentLiteType(id=s.id, name=s.name, surname=s.surname) for s in getattr(center, "students", [])],
                courses=[CourseLiteType(id=c.id, title=c.title) for c in getattr(center, "courses", [])],
            )
        except Exception:
            return None

    @strawberry.field
    async def education_centers(
        self,
        info,
        page: int = 1,
        size: int = 20,
        search: Optional[str] = None,
        region: Optional[str] = None
    ) -> EducationCenterListType | ErrorResponse:
        db: AsyncSession = info.context["db"]

        try:
            skip = (page - 1) * size
            result = await education_center.get_multi(
                db,
                skip=skip,
                limit=size,
                search=search,
                region=region
            )

            items = []
            for center in result.items:
                stats = await education_center.get_center_stats(db, center.id)
                items.append(EducationCenterType(
                    id=center.id,
                    name=center.name,
                    description=center.description,
                    address=center.address,
                    latitude=center.latitude,
                    longitude=center.longitude,
                    email=center.email,
                    website=center.website,
                    instagram=center.instagram,
                    telegram=center.telegram,
                    region=center.region.value,
                    radius=center.radius,
                    profile_image=center.profile_image,
                    created_at=center.created_at,
                    updated_at=center.updated_at,
                    teachers_count=stats.get("teachers_count"),
                    students_count=stats.get("students_count"),
                    courses_count=stats.get("courses_count"),
                ))

            pagination = PaginationInfo(
                total=result.total,
                page=result.page,
                size=result.size,
                pages=result.pages
            )

            return EducationCenterListType(items=items, pagination=pagination)
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to fetch education centers: {str(e)}")

    @strawberry.field
    async def my_education_center(
        self,
        info
    ) -> Optional[EducationCenterType]:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            center = await education_center.get_by_user_id(db, current_user.id)
            if not center:
                return None

            stats = await education_center.get_center_stats(db, center.id)

            return EducationCenterType(
                id=center.id,
                name=center.name,
                description=center.description,
                address=center.address,
                latitude=center.latitude,
                longitude=center.longitude,
                email=center.email,
                website=center.website,
                instagram=center.instagram,
                telegram=center.telegram,
                region=center.region.value,
                radius=center.radius,
                profile_image=center.profile_image,
                created_at=center.created_at,
                updated_at=center.updated_at,
                teachers_count=stats.get("teachers_count"),
                students_count=stats.get("students_count"),
                courses_count=stats.get("courses_count"),
            )
        except Exception:
            return None

    @strawberry.mutation
    async def create_education_center(
        self,
        info,
        input: EducationCenterCreateInput
    ) -> ErrorResponse | EducationCenterType:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            existing_center = await education_center.get_by_user_id(db, current_user.id)
            if existing_center:
                return ErrorResponse(success=False, message="User already has an education center")

            create_data = EducationCenterCreate(
                name=input.name,
                description=input.description,
                address=input.address,
                latitude=input.latitude,
                longitude=input.longitude,
                email=input.email,
                website=input.website,
                instagram=input.instagram,
                telegram=input.telegram,
                region=UzbRegions(input.region),
                radius=input.radius,
                profile_image=input.profile_image,
                user_id=current_user.id
            )

            center = await education_center.create(db, create_data, current_user)

            return EducationCenterType(
                id=center.id,
                name=center.name,
                description=center.description,
                address=center.address,
                latitude=center.latitude,
                longitude=center.longitude,
                email=center.email,
                website=center.website,
                instagram=center.instagram,
                telegram=center.telegram,
                region=center.region.value,
                radius=center.radius,
                profile_image=center.profile_image,
                created_at=center.created_at,
                updated_at=center.updated_at
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to create education center: {str(e)}")

    @strawberry.mutation
    async def update_education_center(
        self,
        info,
        center_id: uuid.UUID,
        input: EducationCenterUpdateInput
    ) -> ErrorResponse | EducationCenterType:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            center = await education_center.get(db, center_id)
            if not center:
                return ErrorResponse(success=False, message="Education center not found")

            if center.user_id != current_user.id:  # fixed ownership check
                return ErrorResponse(success=False, message="You can only update your own education center")

            update_data = EducationCenterUpdate(
                name=input.name,
                description=input.description,
                address=input.address,
                latitude=input.latitude,
                longitude=input.longitude,
                email=input.email,
                website=input.website,
                instagram=input.instagram,
                telegram=input.telegram,
                region=input.region,
                radius=input.radius,
                profile_image=input.profile_image
            )

            updated_center = await education_center.update(db, center, update_data)

            return EducationCenterType(
                id=updated_center.id,
                name=updated_center.name,
                description=updated_center.description,
                address=updated_center.address,
                latitude=updated_center.latitude,
                longitude=updated_center.longitude,
                email=updated_center.email,
                website=updated_center.website,
                instagram=updated_center.instagram,
                telegram=updated_center.telegram,
                region=updated_center.region.value,
                radius=updated_center.radius,
                profile_image=updated_center.profile_image,
                created_at=updated_center.created_at,
                updated_at=updated_center.updated_at
            )
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to update education center: {str(e)}")

    @strawberry.mutation
    async def delete_education_center(
        self,
        info,
        center_id: uuid.UUID
    ) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            center = await education_center.get(db, center_id)
            if not center:
                return ErrorResponse(success=False, message="Education center not found")

            if center.user_id != current_user.id:  # fixed ownership check
                return ErrorResponse(success=False, message="You can only delete your own education center")

            success = await education_center.delete(db, center_id)
            if success:
                return SuccessResponse(success=True, message="Education center deleted successfully")
            return ErrorResponse(success=False, message="Failed to delete education center")
        except Exception as e:
            return ErrorResponse(success=False, message=f"Failed to delete education center: {str(e)}")

    @strawberry.mutation
    async def add_teacher_to_center(
        self,
        info,
        center_id: uuid.UUID,
        teacher_id: uuid.UUID
    ) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            center = await education_center.get(db, center_id)
            if not center:
                return ErrorResponse(success=False, message="Education center not found")

            if center.user_id != current_user.id:
                return ErrorResponse(success=False, message="You can only manage your own education center")

            success = await education_center.add_teacher(db, center_id, teacher_id)
            if not success:
                return ErrorResponse(success=False, message="Failed to add teacher to center")

            return SuccessResponse(success=True, message="Teacher added to center successfully")
        except Exception as e:
            return ErrorResponse(success=False, message=f"Error: {str(e)}")

    @strawberry.mutation
    async def remove_teacher_from_center(
        self,
        info,
        center_id: uuid.UUID,
        teacher_id: uuid.UUID
    ) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            center = await education_center.get(db, center_id)
            if not center:
                return ErrorResponse(success=False, message="Education center not found")

            if center.user_id != current_user.id:
                return ErrorResponse(success=False, message="You can only manage your own education center")

            success = await education_center.remove_teacher(db, center_id, teacher_id)
            if not success:
                return ErrorResponse(success=False, message="Failed to remove teacher from center")

            return SuccessResponse(success=True, message="Teacher removed from center successfully")
        except Exception as e:
            return ErrorResponse(success=False, message=f"Error: {str(e)}")

    @strawberry.mutation
    async def add_student_to_center(
        self,
        info,
        center_id: uuid.UUID,
        student_id: uuid.UUID
    ) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            center = await education_center.get(db, center_id)
            if not center:
                return ErrorResponse(success=False, message="Education center not found")

            if center.user_id != current_user.id:
                return ErrorResponse(success=False, message="You can only manage your own education center")

            success = await education_center.add_student(db, center_id, student_id)
            if not success:
                return ErrorResponse(success=False, message="Failed to add student to center")

            return SuccessResponse(success=True, message="Student added to center successfully")
        except Exception as e:
            return ErrorResponse(success=False, message=f"Error: {str(e)}")

    @strawberry.mutation
    async def remove_student_from_center(
        self,
        info,
        center_id: uuid.UUID,
        student_id: uuid.UUID
    ) -> ErrorResponse | SuccessResponse:
        db: AsyncSession = info.context["db"]
        current_user: User = info.context["current_user"]

        try:
            center = await education_center.get(db, center_id)
            if not center:
                return ErrorResponse(success=False, message="Education center not found")

            if center.user_id != current_user.id:
                return ErrorResponse(success=False, message="You can only manage your own education center")

            success = await education_center.remove_student(db, center_id, student_id)
            if not success:
                return ErrorResponse(success=False, message="Failed to remove student from center")

            return SuccessResponse(success=True, message="Student removed from center successfully")
        except Exception as e:
            return ErrorResponse(success=False, message=f"Error: {str(e)}")

