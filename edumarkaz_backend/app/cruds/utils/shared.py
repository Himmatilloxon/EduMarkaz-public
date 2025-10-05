import logging
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from edumarkaz_backend.app.models.education_center import EducationCenter
from edumarkaz_backend.app.models.parent import Parent
from edumarkaz_backend.app.models.student import Student
from edumarkaz_backend.app.models.teacher import Teacher

logger = logging.getLogger(__name__)

async def get_parent_by_id(db: AsyncSession, parent_id: UUID) -> Parent | None:
    logger.info(f"[GET_PARENT] Looking up Parent by ID: {parent_id}")
    result = await db.execute(
        select(Parent)
        .options(selectinload(Parent.user))
        .where(Parent.id == parent_id)
    )
    parent = result.scalar_one_or_none()
    if parent:
        logger.info(f"[GET_PARENT] Found Parent: {parent.id}, user_id: {parent.user.id if parent.user else None}")
    else:
        logger.warning(f"[GET_PARENT] No Parent found with ID: {parent_id}")
    return parent


async def get_student_by_id(db: AsyncSession, student_id: UUID) -> Student | None:
    logger.info(f"[GET_STUDENT] Looking up Student by ID: {student_id}")
    result = await db.execute(
        select(Student)
        .options(selectinload(Student.user))
        .where(Student.id == student_id)
    )
    student = result.scalar_one_or_none()
    if student:
        logger.info(f"[GET_STUDENT] Found Student: {student.id}, user_id: {student.user.id if student.user else None}")
    else:
        logger.warning(f"[GET_STUDENT] No Student found with ID: {student_id}")
    return student


async def get_education_center_by_id(db: AsyncSession, center_id: UUID) -> EducationCenter | None:
    logger.info(f"[GET_CENTER] Looking up EducationCenter by ID: {center_id}")
    result = await db.execute(
        select(EducationCenter)
        .options(
            selectinload(EducationCenter.teachers).selectinload(Teacher.user),
            selectinload(EducationCenter.user)
        )
        .where(EducationCenter.id == center_id)
    )
    center = result.scalar_one_or_none()
    if center:
        logger.info(f"[GET_CENTER] Found EducationCenter: {center.id} "
                    f"with {len(center.teachers)} teachers, "
                    f"user_id: {center.user.id if center.user else None}")
    else:
        logger.warning(f"[GET_CENTER] No EducationCenter found with ID: {center_id}")
    return center
