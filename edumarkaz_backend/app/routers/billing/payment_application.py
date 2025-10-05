import logging
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from shared.enums import UserType, PaymentStatus
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.billing_mode.payment_application import PaymentApplicationOut, PaymentApplicationCreate, \
    PaymentApplicationUpdateStatus
from shared.utils.security import get_current_user
from edumarkaz_backend.app.cruds.billing import payment_application as crud

router = APIRouter(prefix="/payment-applications", tags=["Payment Applications"])
logger = logging.getLogger(__name__)


# Applicant creates a payment application
@router.post("/", response_model=PaymentApplicationOut, status_code=200)
async def apply_payment(
    payload: PaymentApplicationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"📥 Payment application by user {current_user.id} for plan {payload.plan}")
    return await crud.create_payment_application(db, applicant_id=current_user.id, data=payload)


# Admin lists all applications
@router.get("/", response_model=List[PaymentApplicationOut])
async def list_all_applications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    search: Optional[str] = Query(None),
    sort_order: Optional[str] = Query("asc", pattern="^(asc|desc)$"),
    # Use `pattern` instead of `regex` in recent FastAPI
    status: Optional[PaymentStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100)
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(status_code=403, detail="Not authorized")

    results = await crud.get_all_applications(db, search, sort_order, status, skip, limit)
    logger.info(f"Found applications: {len(results)}")
    for application in results:
        logger.info(f"<UNK> Application {application.id}: {application.status}, path = {application.path}")
    return results


# User fetches their own applications
@router.get("/me", response_model=List[PaymentApplicationOut])
async def my_applications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"📤 User {current_user.id} fetching their own payment applications")
    return await crud.get_applications_by_applicant(db, current_user.id)


# Admin updates status
@router.put("/{app_id}/status", response_model=PaymentApplicationOut)
async def update_status(
    app_id: UUID,
    payload: PaymentApplicationUpdateStatus,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"❌ User {current_user.id} tried to update application {app_id} status")
        raise HTTPException(status_code=403, detail="Only admin can update status")

    logger.info(f"🔄 Admin {current_user.id} updating status of application {app_id} to {payload.status}")
    result = await crud.update_payment_status(db, app_id, payload.status)
    if not result:
        logger.error(f"⚠️ Application {app_id} not found for status update")
        raise HTTPException(status_code=404, detail="Application not found")
    return result


# Admin deletes a payment record
@router.delete("/{app_id}", status_code=204)
async def delete_application(
    app_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"❌ User {current_user.id} tried to delete application {app_id}")
        raise HTTPException(status_code=403, detail="Only admin can delete")

    logger.info(f"🗑️ Admin {current_user.id} deleting application {app_id}")
    success = await crud.delete_payment_application(db, app_id)
    if not success:
        logger.error(f"⚠️ Failed to delete application {app_id} - Not found")
        raise HTTPException(status_code=404, detail="Application not found")