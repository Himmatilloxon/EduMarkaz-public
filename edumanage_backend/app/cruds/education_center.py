import uuid
from typing import Optional, Dict, Any
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from edumanage_backend.app.models.education_center import EducationCenter
from shared.app.models.auth.users import User
from edumanage_backend.app.schemas.education_center import (
    EducationCenterCreate,
    EducationCenterUpdate,
    EducationCenterListResponse
)


class EducationCenterCRUD:
    """CRUD operations for EducationCenter"""

    async def create(
        self,
        db: AsyncSession,
        obj_in: EducationCenterCreate,
        user: User
    ) -> EducationCenter:
        """Create a new education center"""
        # Check if user already has an education center
        existing_center = await self.get_by_user_id(db, user_id=user.id)
        if existing_center:
            raise ValueError("User already has an education center")
        
        # Create the education center
        db_obj = EducationCenter(
            id=user.id,  # Use user ID as center ID
            name=obj_in.name,
            description=obj_in.description,
            address=obj_in.address,
            latitude=obj_in.latitude,
            longitude=obj_in.longitude,
            email=obj_in.email,
            website=obj_in.website,
            instagram=obj_in.instagram,
            telegram=obj_in.telegram,
            region=obj_in.region,
            radius=obj_in.radius,
            profile_image=obj_in.profile_image
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get(
        self,
        db: AsyncSession,
        center_id: uuid.UUID
    ) -> Optional[EducationCenter]:
        """Get education center by ID"""
        result = await db.execute(
            select(EducationCenter)
            .where(EducationCenter.id == center_id)
            .options(selectinload(EducationCenter.user))
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(
        self,
        db: AsyncSession,
        user_id: uuid.UUID
    ) -> Optional[EducationCenter]:
        """Get education center by user ID"""
        result = await db.execute(
            select(EducationCenter)
            .where(EducationCenter.id == user_id)
            .options(selectinload(EducationCenter.user))
        )
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        db: AsyncSession,
        *,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        region: Optional[str] = None
    ) -> EducationCenterListResponse:
        """Get multiple education centers with pagination and filtering"""
        query = select(EducationCenter).options(selectinload(EducationCenter.user))
        
        # Apply filters
        filters = []
        if search:
            search_filter = or_(
                EducationCenter.name.ilike(f"%{search}%"),
                EducationCenter.description.ilike(f"%{search}%"),
                EducationCenter.address.ilike(f"%{search}%")
            )
            filters.append(search_filter)
        
        if region:
            filters.append(EducationCenter.region == region)
        
        if filters:
            query = query.where(and_(*filters))
        
        # Get total count
        count_query = select(func.count(EducationCenter.id))
        if filters:
            count_query = count_query.where(and_(*filters))
        
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        
        # Get paginated results
        query = query.offset(skip).limit(limit).order_by(EducationCenter.created_at.desc())
        result = await db.execute(query)
        items = result.scalars().all()
        
        # Calculate pagination info
        pages = (total + limit - 1) // limit if limit > 0 else 0
        page = (skip // limit) + 1 if limit > 0 else 1
        
        return EducationCenterListResponse(
            items=items,
            total=total,
            page=page,
            size=limit,
            pages=pages
        )

    async def update(
        self,
        db: AsyncSession,
        db_obj: EducationCenter,
        obj_in: EducationCenterUpdate
    ) -> EducationCenter:
        """Update education center"""
        update_data = obj_in.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(
        self,
        db: AsyncSession,
        center_id: uuid.UUID
    ) -> bool:
        """Delete education center"""
        result = await db.execute(
            select(EducationCenter).where(EducationCenter.id == center_id)
        )
        db_obj = result.scalar_one_or_none()
        
        if db_obj:
            await db.delete(db_obj)
            await db.commit()
            return True
        return False

    async def get_with_relations(
        self,
        db: AsyncSession,
        center_id: uuid.UUID
    ) -> Optional[EducationCenter]:
        """Get education center with all relationships"""
        result = await db.execute(
            select(EducationCenter)
            .where(EducationCenter.id == center_id)
            .options(
                selectinload(EducationCenter.user),
                selectinload(EducationCenter.teachers),
                selectinload(EducationCenter.students)
            )
        )
        return result.scalar_one_or_none()

    async def get_center_stats(
        self,
        db: AsyncSession,
        center_id: uuid.UUID
    ) -> Dict[str, Any]:
        """Get education center statistics"""
        center = await self.get(db, center_id)
        if not center:
            return {}
        
        # Get counts for related entities
        from edumanage_backend.app.models.teacher import Teacher
        from edumanage_backend.app.models.student import Student
        from edumanage_backend.app.models.course import Course
        
        # Teachers count
        teachers_result = await db.execute(
            select(func.count(Teacher.id))
            .join(EducationCenter.teachers)
            .where(EducationCenter.id == center_id)
        )
        teachers_count = teachers_result.scalar() or 0
        
        # Students count
        students_result = await db.execute(
            select(func.count(Student.id))
            .join(EducationCenter.students)
            .where(EducationCenter.id == center_id)
        )
        students_count = students_result.scalar() or 0
        
        # Courses count (through teachers)
        courses_result = await db.execute(
            select(func.count(Course.id))
            .join(Teacher, Course.teacher_id == Teacher.id)
            .join(EducationCenter.teachers)
            .where(EducationCenter.id == center_id)
        )
        courses_count = courses_result.scalar() or 0
        
        return {
            "teachers_count": teachers_count,
            "students_count": students_count,
            "courses_count": courses_count
        }

    async def add_teacher(
        self,
        db: AsyncSession,
        center_id: uuid.UUID,
        teacher_id: uuid.UUID
    ) -> bool:
        """Add teacher to education center"""
        from edumanage_backend.app.models.teacher import Teacher
        
        # Get center and teacher
        center = await self.get(db, center_id)
        teacher_result = await db.execute(
            select(Teacher).where(Teacher.id == teacher_id)
        )
        teacher = teacher_result.scalar_one_or_none()
        
        if not center or not teacher:
            return False
        
        # Add teacher to center
        center.teachers.append(teacher)
        await db.commit()
        return True

    async def remove_teacher(
        self,
        db: AsyncSession,
        center_id: uuid.UUID,
        teacher_id: uuid.UUID
    ) -> bool:
        """Remove teacher from education center"""
        center = await self.get_with_relations(db, center_id)
        if not center:
            return False
        
        # Find and remove teacher
        teacher_to_remove = None
        for teacher in center.teachers:
            if teacher.id == teacher_id:
                teacher_to_remove = teacher
                break
        
        if teacher_to_remove:
            center.teachers.remove(teacher_to_remove)
            await db.commit()
            return True
        return False

    async def add_student(
        self,
        db: AsyncSession,
        center_id: uuid.UUID,
        student_id: uuid.UUID
    ) -> bool:
        """Add student to education center"""
        from edumanage_backend.app.models.student import Student
        
        # Get center and student
        center = await self.get(db, center_id)
        student_result = await db.execute(
            select(Student).where(Student.id == student_id)
        )
        student = student_result.scalar_one_or_none()
        
        if not center or not student:
            return False
        
        # Add student to center
        center.students.append(student)
        await db.commit()
        return True

    async def remove_student(
        self,
        db: AsyncSession,
        center_id: uuid.UUID,
        student_id: uuid.UUID
    ) -> bool:
        """Remove student from education center"""
        center = await self.get_with_relations(db, center_id)
        if not center:
            return False
        
        # Find and remove student
        student_to_remove = None
        for student in center.students:
            if student.id == student_id:
                student_to_remove = student
                break
        
        if student_to_remove:
            center.students.remove(student_to_remove)
            await db.commit()
            return True
        return False


# Create instance
education_center = EducationCenterCRUD()
