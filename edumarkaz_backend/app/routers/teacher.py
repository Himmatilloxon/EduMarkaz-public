import uuid
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from shared.enums import CourseCategoryType, UserType
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.education_center import EducationCenterResponse
from edumarkaz_backend.app.schemas.teacher import TeacherCreate, TeacherUpdate, TeacherResponse
from edumarkaz_backend.app.cruds import teacher as cruds
from shared.utils.security import get_current_user

router = APIRouter(prefix="/teachers", tags=["Teachers"])
logger = logging.getLogger(__name__)

# ----------------- Create Teacher -----------------
@router.post("/", response_model=TeacherResponse)
async def create_teacher(teacher_data: TeacherCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="User not allowed to create teacher")

    logger.info(f"[POST /teachers] Creating teacher with data: {teacher_data}")
    try:
        teacher = await cruds.create_teacher(db, teacher_data)
        logger.info(f"Teacher created with ID: {teacher.id}")
        return teacher
    except Exception as e:
        logger.error(f"Failed to create teacher: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# ----------------- Get All Teachers -----------------
@router.get("/", response_model=List[TeacherResponse])
async def get_teachers(
    search: Optional[str] = None,
    specialization: CourseCategoryType = CourseCategoryType.all,
    min_experience: Optional[int] = None,
    min_rating: Optional[float] = None,
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    logger.info(f"[GET /teachers] Fetching teachers: search={search}, specialization={specialization}, experience>={min_experience}, rating>={min_rating}")
    teachers = await cruds.get_all_teachers(
        db, search, specialization, min_experience, min_rating, limit, skip
    )
    logger.info(f"Returned {len(teachers)} teachers")
    return teachers

# ----------------- Get One Teacher -----------------
@router.get("/{teacher_id}", response_model=TeacherResponse)
async def get_teacher(teacher_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"[GET /teachers/{teacher_id}] Fetching teacher")
    teacher = await cruds.get_teacher(db, teacher_id)
    if not teacher:
        logger.warning(f"Teacher {teacher_id} not found")
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher

# ----------------- Update Teacher -----------------
@router.put("/{teacher_id}", response_model=TeacherResponse)
async def update_teacher(teacher_id: uuid.UUID, updates: TeacherUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.admin or current_user.id != teacher_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to update student")

    logger.info(f"[PUT /teachers/{teacher_id}] Updating teacher with: {updates}")
    teacher = await cruds.update_teacher(db, teacher_id, updates)
    if not teacher:
        logger.warning(f"Teacher {teacher_id} not found for update")
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher

# ----------------- Delete Teacher -----------------
@router.delete("/{teacher_id}")
async def delete_teacher(teacher_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.admin or current_user.id != teacher_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to update student")

    logger.info(f"[DELETE /teachers/{teacher_id}] Deleting teacher")
    teacher = await cruds.delete_teacher(db, teacher_id)
    if not teacher:
        logger.warning(f"Teacher {teacher_id} not found for deletion")
        raise HTTPException(status_code=404, detail="Teacher not found")
    logger.info(f"Teacher {teacher_id} deleted successfully")
    return {"message": "Teacher deleted successfully"}

# ----------------- Link Teacher to Center -----------------
@router.post("/{teacher_id}/centers/{center_id}")
async def link_teacher_to_center(teacher_id: uuid.UUID, center_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.admin or current_user.id != teacher_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to update student")

    logger.info(f"[POST /teachers/{teacher_id}/centers/{center_id}] Linking teacher to center")
    success = await cruds.link_teacher_to_center(db, teacher_id, center_id)
    if not success:
        logger.warning(f"Failed to link teacher {teacher_id} to center {center_id}")
        raise HTTPException(status_code=400, detail="Unable to link teacher to center")
    return {"message": "Teacher linked to center successfully"}

# ----------------- Unlink Teacher from Center -----------------
@router.delete("/{teacher_id}/centers/{center_id}")
async def unlink_center_from_teacher(teacher_id: uuid.UUID, center_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.admin or current_user.id != teacher_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to update student")

    logger.info(f"[DELETE /teachers/{teacher_id}/centers/{center_id}] Unlinking teacher from center")
    success = await cruds.unlink_center_from_teacher(db, teacher_id, center_id)
    if not success:
        logger.warning(f"Failed to unlink teacher {teacher_id} from center {center_id}")
        raise HTTPException(status_code=400, detail="Unable to unlink teacher from center")
    return {"message": "Center unlinked from teacher successfully"}

# ----------------- Get Linked Centers -----------------
@router.get("/{teacher_id}/centers", response_model=List[EducationCenterResponse])
async def get_teacher_centers(teacher_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"[GET /teachers/{teacher_id}/centers] Fetching linked centers")
    centers = await cruds.get_teacher_centers(db, teacher_id)
    logger.info(f"Returned {len(centers)} centers for teacher {teacher_id}")
    return centers
