import uuid
from sqlalchemy import func
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import get_db
from shared.enums import UserType
from edumarkaz_backend.app.schemas.student import StudentCreate, StudentUpdate, StudentResponse
from edumarkaz_backend.app.cruds import student as cruds
from typing import List
from shared.app.models.auth.users import User
from shared.utils.security import get_current_user, get_user_or_404

router = APIRouter(prefix="/student", tags=["Student"])

@router.post("/", response_model=StudentResponse)
async def create_student(student_data: StudentCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Ensure that user exists before creating student
    if current_user.user_type == UserType.admin:
        raise HTTPException(status_code=403, detail="Invalid credentials")

    user = await cruds.get_student_by_id(db, student_data.student_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return await cruds.create_student(student_data, db)

@router.put("/{student_id}", response_model=StudentResponse)
async def update_student(student_id: uuid.UUID, student_data: StudentUpdate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Ensure the student exists
    if current_user.user_type != UserType.admin or current_user.id != student_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to update student")

    student = await cruds.update_student(db, student_id, student_data)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Proceed with update
    for key, value in student_data.model_dump(exclude_unset=True).items():
        setattr(student, key, value)
    student.updated_at = func.now()

    await db.commit()
    await db.refresh(student)
    return student

@router.delete("/{student_id}")
async def delete_student(student_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Ensure the student exists
    if current_user.user_type != UserType.admin or current_user.id != student_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to delete student")

    student = await cruds.get_student_by_id(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    await cruds.delete_student(db, student_id)

    return {"message": "Student deleted"}

@router.get("/{student_id}", response_model=StudentResponse)
async def get_student(student_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Ensure the student exists
    student = await cruds.get_student_by_id(db, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@router.get("/", response_model=List[StudentResponse])
async def get_students(
    search: str = None,
    center_id: uuid.UUID = None,
    teacher_id: uuid.UUID = None,
    limit: int = 10,
    skip: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    # Ensure user exists for the operation
    user = await get_user_or_404(db, current_user.id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return await cruds.get_all_students(db, search, center_id, teacher_id, limit, skip)

@router.get("/{student_id}/parents")
async def get_student_parents(student_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    parents = await cruds.get_student_parents(db, student_id)
    return parents


@router.post("/{student_id}/parents/{parent_id}")
async def link_parent_to_student(student_id: uuid.UUID, parent_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.admin or current_user.id != student_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to link parents")

    success = await cruds.link_parent_to_student(db, student_id, parent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Student or Parent not found or already linked")
    return {"message": "Parent linked to student"}


@router.delete("/{student_id}/parents/{parent_id}")
async def unlink_parent_from_student(student_id: uuid.UUID, parent_id: uuid.UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.admin or current_user.id != student_id:
        raise HTTPException(status_code=403, detail=f"User {current_user.id} not allowed to delete link")

    success = await cruds.unlink_parent_from_student(db, student_id, parent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Link not found")
    return {"message": "Parent unlinked from student"}
