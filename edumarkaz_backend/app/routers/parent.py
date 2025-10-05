from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from shared.database import get_db
from edumarkaz_backend.app.schemas.parent import ParentResponse, ParentUpdate
from edumarkaz_backend.app.cruds import parent as cruds
from shared.app.models.auth.users import User
from shared.utils.security import get_current_user
from typing import List

router = APIRouter(prefix="/parent", tags=["Parents"])


# Admin or owner check dependency
async def admin_or_owner_required(parent_id: UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    parent = await cruds.get_parent_by_id(db, parent_id)
    if parent is None:
        raise HTTPException(status_code=404, detail="Parent not found")

    if current_user.id != parent.id:
        raise HTTPException(status_code=403, detail="You are not the owner of the parent")

    if current_user.user_type != "admin" and parent.id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return current_user


@router.put("/{parent_id}", response_model=ParentResponse)
async def update_parent(
        parent_id: UUID,
        parent_data: ParentUpdate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    await admin_or_owner_required(parent_id, db, current_user)

    parent = await cruds.update_parent(db, parent_id, parent_data)
    if not parent:
        raise HTTPException(status_code=404, detail="Parent not found")
    return parent


@router.delete("/{parent_id}")
async def delete_parent(
        parent_id: UUID,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    await admin_or_owner_required(parent_id, db, current_user)

    success = await cruds.delete_parent(db, parent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Parent not found")
    return {"message": "Parent deleted"}


@router.get("/{parent_id}", response_model=ParentResponse)
async def get_parent(parent_id: UUID, db: AsyncSession = Depends(get_db)):
    parent = await cruds.get_parent_by_id(db, parent_id)
    if not parent:
        raise HTTPException(status_code=404, detail="Parent not found")
    return parent


@router.get("/", response_model=List[ParentResponse])
async def get_all_parents(
        search: str = None,
        limit: int = 10,
        skip: int = 0,
        db: AsyncSession = Depends(get_db)
):
    return await cruds.get_all_parents(db, search, limit, skip)


@router.get("/{parent_id}/students")
async def get_parent_students(parent_id: UUID, db: AsyncSession = Depends(get_db)):
    students = await cruds.get_parent_students(db, parent_id)
    return students


@router.post("/{parent_id}/students/{student_id}")
async def link_student_to_parent(parent_id: UUID, student_id: UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    await admin_or_owner_required(parent_id, db, current_user)

    success = await cruds.link_student_to_parent(db, parent_id, student_id)
    if not success:
        raise HTTPException(status_code=404, detail="Parent or Student not found or already linked")
    return {"message": "Student linked to parent"}


@router.delete("/{parent_id}/students/{student_id}")
async def unlink_student_from_parent(parent_id: UUID, student_id: UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    await admin_or_owner_required(parent_id, db, current_user)

    success = await cruds.unlink_student_from_parent(db, parent_id, student_id)
    if not success:
        raise HTTPException(status_code=404, detail="Link not found")
    return {"message": "Student unlinked from parent"}
