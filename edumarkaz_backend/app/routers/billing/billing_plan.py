import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from edumarkaz_backend.app.cruds.billing.billing_plan import create_billing_plan, get_all_billing_plans, get_billing_plan_by_id, \
    update_billing_plan, delete_billing_plan
from shared.database import get_db
from shared.enums import UserType
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.billing_mode.billing_plan import BillingPlanOut, BillingPlanCreate, BillingPlanUpdate
from shared.utils.security import get_current_user

router = APIRouter(prefix="/billing-plans", tags=["Billing Plans"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=BillingPlanOut, status_code=200)
async def create_plan(
    payload: BillingPlanCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to create plan without admin rights")
        raise HTTPException(status_code=403, detail="Only admins can create billing plans")

    logger.info(f"Admin {current_user.id} creating billing plan: {payload.title}")
    return await create_billing_plan(db, payload)

@router.get("/", response_model=List[BillingPlanOut])
async def list_plans(db: AsyncSession = Depends(get_db)):
    logger.info("Listing all billing plans")
    return await get_all_billing_plans(db)

@router.get("/{plan_id}", response_model=BillingPlanOut)
async def retrieve_plan(plan_id: UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"Retrieving billing plan {plan_id}")
    plan = await get_billing_plan_by_id(db, plan_id)
    if not plan:
        logger.warning(f"Billing plan {plan_id} not found")
        raise HTTPException(404, "Plan not found")
    return plan

@router.put("/{plan_id}", response_model=BillingPlanOut)
async def update_plan(
    plan_id: UUID,
    payload: BillingPlanUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to update plan {plan_id} without admin rights")
        raise HTTPException(status_code=403, detail="Only admins can update billing plans")

    logger.info(f"Admin {current_user.id} updating plan {plan_id}")
    plan = await update_billing_plan(db, plan_id, payload)
    if not plan:
        logger.warning(f"Billing plan {plan_id} not found during update")
        raise HTTPException(404, "Plan not found")
    return plan

@router.delete("/{plan_id}", status_code=204)
async def delete_plan(
    plan_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        logger.warning(f"User {current_user.id} attempted to delete plan {plan_id} without admin rights")
        raise HTTPException(status_code=403, detail="Only admins can delete billing plans")

    logger.info(f"Admin {current_user.id} deleting plan {plan_id}")
    success = await delete_billing_plan(db, plan_id)
    if not success:
        logger.warning(f"Billing plan {plan_id} not found during delete")
        raise HTTPException(404, "Plan not found")