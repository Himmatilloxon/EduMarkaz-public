import logging
import uuid
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import get_db
from shared.enums import FileTargetType
from edumarkaz_backend.app.models.achievement import Achievement
from edumarkaz_backend.app.models.admin import Admin
from edumarkaz_backend.app.models.course import Course
from edumarkaz_backend.app.models.education_center import EducationCenter
from edumarkaz_backend.app.models.parent import Parent
from edumarkaz_backend.app.models.sponsored import Sponsored
from edumarkaz_backend.app.models.student import Student
from edumarkaz_backend.app.models.teacher import Teacher
from edumarkaz_backend.app.schemas.file import FileUploadCreate, FileUploadResponse, FileDeleteRequest, TargetIDsRequest
from edumarkaz_backend.app.cruds import file as cruds
from shared.app.models.auth.users import User
from shared.service.file_service import upload_file_to_space
from shared.utils.security import get_current_user
from typing import List

router = APIRouter(prefix="/files", tags=["File Upload"])

logger = logging.getLogger(__name__)

@router.post("/", response_model=FileUploadResponse)
async def upload_file(
    uploaded_file: UploadFile = File(...),
    file_type: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Create unique filename
    unique_filename = f"{uuid.uuid4()}_{uploaded_file.filename}"
    folder = file_type or "others"

    # Upload to DigitalOcean Spaces
    try:
        file_url = await upload_file_to_space(uploaded_file.file, unique_filename, folder=folder)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

    # Save DB record
    file_record = FileUploadCreate(
        filename=uploaded_file.filename,
        path=file_url,  # public URL instead of a local path
        type=file_type,
        uploaded_by_id=current_user.id
    )
    return await cruds.create_file(db, file_record, user_id=current_user.id)

@router.post("/by-targets", response_model=List[FileUploadResponse])
async def get_files_by_target_ids(
    request: TargetIDsRequest,
    db: AsyncSession = Depends(get_db)
):
    files = await cruds.get_files_by_target_ids(db, request.ids)
    if not files:
        raise HTTPException(status_code=404, detail="No files found for provided target IDs")
    return files

@router.get("/by-target/{target_id}", response_model=List[FileUploadResponse])
async def get_files_by_target_id(target_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    files = await cruds.get_files_by_target_id(db, target_id)
    if not files:
        raise HTTPException(status_code=404, detail="No files found for this target")
    logger.info(f"Found {len(files)} files for target_id={target_id}")
    for file in files:
        logger.info(
            f" - File: id={file.id}, filename={file.filename}, path={file.path}, uploaded_by={file.uploaded_by_id}")
    return files


@router.get("/{file_id}", response_model=FileUploadResponse)
async def get_file(file_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    file = await cruds.get_file_by_id(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")

    logger.info(f"File: {file}")

    return file

@router.get("/", response_model=List[FileUploadResponse])
async def list_files(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    return await cruds.get_files(db, skip=skip, limit=limit)


@router.delete("/bulk")
async def delete_files_bulk(request: FileDeleteRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):

    not_found = []
    for file_id in request.file_ids:
        file = await cruds.get_file_by_id(db, file_id)
        if not file:
            not_found.append(file_id)
            continue
        if current_user.id != file.uploaded_by_id:
            logger.info(f"File {file_id} not found for user {current_user.id}")
            not_found.append(file_id)
            continue
        logger.info(f"Deleting file: {file_id}")
        success = await cruds.delete_file(db, file_id)
        if not success:
            not_found.append(str(file_id))

    result = {
        "deleted": len(request.file_ids) - len(not_found),
        "not_found": not_found
    }

    logger.info(f"Bulk Delete Files: {result}")
    return result

@router.delete("/{file_id}")
async def delete_file(file_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    file = await cruds.get_file_by_id(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")

    if current_user.id != file.uploaded_by_id:
        raise HTTPException(status_code=403, detail="Invalid credentials")
    success = await cruds.delete_file(db, file_id)
    if not success:
        raise HTTPException(status_code=404, detail="File not found")
    return {"message": "File deleted"}

ENTITY_MODELS = {
    "course": Course,
    "teacher": Teacher,
    "student": Student,
    "parent": Parent,
    "education_center": EducationCenter,
    "admin": Admin,
    "achievement" : Achievement,
    "sponsored" : Sponsored,
}

@router.post("/upload/images/{entity_type}/{entity_id}")
async def upload_images(
    entity_type: FileTargetType = Path(...),
    entity_id: uuid.UUID = Path(...),
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate entity_type
    model = ENTITY_MODELS.get(entity_type.value)
    if not model:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {entity_type}")

    # Retrieve entity instance
    entity = await db.execute(select(model).where(model.id == entity_id))
    entity = entity.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail=f"{entity_type.capitalize()} not found")

    # Authorization (customize per entity if needed)
    if hasattr(entity, "creator_id") and current_user.user_type != "admin":
        if entity.creator_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to upload image")

    # Upload and save files
    uploaded = []
    for file in files:
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail=f"Invalid file type: {file.filename}")

        result = await cruds.save_profile_image_for_entity(
            db=db,
            entity=model,
            entity_id=entity_id,
            file=file,
            uploaded_by_id=current_user.id,
            entity_type=entity_type,
            folder=f"uploads/images/{entity_type.value}"
        )

        if not result:
            raise HTTPException(status_code=500, detail=f"Could not save {file.filename}")

        uploaded.append({
            "file_id": str(result.id),
            "filename": result.filename,
            "url": result.path
        })

    return {"uploaded_files": uploaded}

@router.post("/upload/payments/{entity_type}/{entity_id}")
async def upload_payment_files(
    entity_type: FileTargetType = Path(...),
    entity_id: uuid.UUID = Path(...),
    files: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    model = ENTITY_MODELS.get(entity_type.value)
    if not model:
        raise HTTPException(status_code=400, detail=f"Invalid entity type: {entity_type}")

    entity = await db.execute(select(model).where(model.id == entity_id))
    entity = entity.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail=f"{entity_type.capitalize()} not found")

    if hasattr(entity, "creator_id") and current_user.user_type != "admin":
        if entity.creator_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to upload files for this entity")

    uploaded = []
    for file in files:

        result = await cruds.save_payment_file_for_entity(
            db=db,
            entity=model,
            entity_id=entity_id,
            file=file,
            uploaded_by_id=current_user.id,
            entity_type=entity_type,
            folder=f"uploads/payments/{entity_type.value}"
        )

        if not result:
            raise HTTPException(status_code=500, detail=f"Could not save {file.filename}")

        uploaded.append({
            "file_id": str(result.id),
            "filename": result.filename,
            "url": result.path
        })

    logger.info(f"Uploaded files: {uploaded}")

    return {"uploaded_files": uploaded}
