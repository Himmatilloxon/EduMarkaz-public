import asyncio
import logging
import uuid
from typing import Type, Union, List

from fastapi import UploadFile, Form, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from shared.enums import FileTargetType
from edumarkaz_backend.app.models.admin import Admin
from edumarkaz_backend.app.models.student import Student
from edumarkaz_backend.app.models.teacher import Teacher
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.parent import Parent

from edumarkaz_backend.app.models.education_center import EducationCenter
from edumarkaz_backend.app.models.file import FileUpload
from edumarkaz_backend.app.models.sponsored import Sponsored
from edumarkaz_backend.app.schemas.file import FileUploadCreate
from shared.service.file_service import upload_file_to_space, delete_file_from_space

logger = logging.getLogger(__name__)

async def create_file(db: AsyncSession, file_data: FileUploadCreate, user_id: uuid.UUID):
    try:
        db_file = FileUpload(**file_data.model_dump(), uploaded_by_id=user_id)
        db.add(db_file)
        await db.commit()
        await db.refresh(db_file)
        return db_file
    except SQLAlchemyError as e:
        await db.rollback()
        raise e

async def get_file_by_id(db: AsyncSession, file_id: uuid.UUID):
    file = await db.execute(select(FileUpload).where(FileUpload.id == file_id))
    return file.scalar_one_or_none()

async def get_files_by_target_id(db: AsyncSession, target_id: uuid.UUID):
    files = await db.execute(select(FileUpload).where(FileUpload.target_id == target_id))
    return files.scalars().all()

async def get_files_by_target_ids(db: AsyncSession, target_ids: List[uuid.UUID]) -> list[type[FileUpload]]:
    files = await db.execute(select(FileUpload).where(FileUpload.target_id.in_(target_ids)))
    return files.scalars().all()

async def get_files(db: AsyncSession, skip: int = 0, limit: int = 10):
    files = await db.execute(select(FileUpload).offset(skip).limit(limit))
    return files.scalars().all()

async def delete_file(db: AsyncSession, file_id: uuid.UUID):
    file = await get_file_by_id(db, file_id)
    if file:
        # Delete from DigitalOcean Spaces in a separate thread
        try:
            await asyncio.to_thread(delete_file_from_space, str(file.path))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

        # Delete from the database
        await db.delete(file)
        await db.commit()
        return True
    return False


EntityType = Type[Union[Student, Teacher, Parent, EducationCenter, Admin, Course, Sponsored]]

async def save_profile_image_for_entity(
    db: AsyncSession,
    entity: EntityType,
    entity_id: uuid.UUID,
    file: UploadFile,
    uploaded_by_id: uuid.UUID,
    entity_type: FileTargetType = Form(...),
    folder: str = "uploads/images"
) -> FileUpload | None:
    # 1. Fetch entity instance
    result = await db.execute(select(entity).where(entity.id == entity_id))
    entity_instance = result.scalar_one_or_none()
    if not entity_instance:
        return None

    # 2. Create the file record without path yet
    file_upload = FileUpload(
        filename=file.filename,
        type="image",
        uploaded_by_id=uploaded_by_id,
        target_id=entity_id,
        target_type=entity_type
    )
    db.add(file_upload)
    await db.flush()  # to get file_upload.id

    # 3. Generate unique filename
    unique_filename = f"{file_upload.id}_{file.filename}"

    # 4. Upload file to cloud
    try:
        file_url = await upload_file_to_space(file.file, unique_filename, folder=folder)
    except Exception:
        await db.rollback()
        return None

    # 5. Update record and commit
    file_upload.path = file_url
    await db.commit()
    await db.refresh(file_upload)

    return file_upload


async def delete_files_by_target(db: AsyncSession, target_id: uuid.UUID, target_type: FileTargetType):
    files = await get_files_by_target_id(db, target_id)

    for file in files:
        try:
            await delete_file_from_space(str(file.path))
            logger.info(f"Deleted file from storage: {file.path}")
        except Exception as e:
            logger.warning(f"Failed to delete file from storage: {file.path} - {str(e)}")

        await db.delete(file)

    await db.commit()  # optional: only if you want to commit here


async def save_payment_file_for_entity(
    db: AsyncSession,
    entity: EntityType,
    entity_id: uuid.UUID,
    file: UploadFile,
    uploaded_by_id: uuid.UUID,
    entity_type: FileTargetType,
    folder: str = "uploads/payments"
) -> FileUpload | None:
    result = await db.execute(select(entity).where(entity.id == entity_id))
    entity_instance = result.scalar_one_or_none()
    if not entity_instance:
        return None

    # 2. Create the file record without path yet
    file_upload = FileUpload(
        filename=file.filename,
        type="payment",
        uploaded_by_id=uploaded_by_id,
        target_id=entity_id,
        target_type=entity_type
    )
    db.add(file_upload)
    await db.flush()

    unique_filename = f"{file_upload.id}_{file.filename}"

    try:
        file_url = await upload_file_to_space(file.file, unique_filename, folder=folder)
    except Exception:
        await db.rollback()
        return None

    # 5. Update record and commit
    file_upload.path = file_url
    await db.commit()
    await db.refresh(file_upload)

    return file_upload
