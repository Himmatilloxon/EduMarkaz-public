import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from uuid import UUID

from edumarkaz_backend.app.models.billing_mods.billing_plan import BillingPlan
from edumarkaz_backend.app.schemas.billing_mode.billing_plan import BillingPlanCreate, BillingPlanUpdate

logger = logging.getLogger("billing.plan")

async def create_billing_plan(db: AsyncSession, payload: BillingPlanCreate) -> BillingPlan:
    logger.info("Creating billing plan", extra={"title": payload.title, "price": payload.price})
    plan = BillingPlan(**payload.model_dump())
    db.add(plan)
    await db.commit()
    await db.refresh(plan)
    logger.info("Billing plan created", extra={"plan_id": str(plan.id)})
    return plan

async def get_all_billing_plans(db: AsyncSession) -> list[BillingPlan]:
    logger.info("Fetching all billing plans")
    result = await db.execute(select(BillingPlan).order_by(BillingPlan.price.asc()))
    plans = result.scalars().all()
    logger.info("Fetched billing plans", extra={"count": len(plans)})
    return plans

async def get_billing_plan_by_id(db: AsyncSession, plan_id: UUID) -> BillingPlan | None:
    logger.info("Fetching billing plan by ID", extra={"plan_id": str(plan_id)})
    result = await db.execute(select(BillingPlan).where(BillingPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if plan:
        logger.info("Billing plan found", extra={"plan_id": str(plan.id)})
    else:
        logger.warning("Billing plan not found", extra={"plan_id": str(plan_id)})
    return plan

async def update_billing_plan(db: AsyncSession, plan_id: UUID, payload: BillingPlanUpdate) -> BillingPlan | None:
    logger.info("Updating billing plan", extra={"plan_id": str(plan_id)})
    plan = await get_billing_plan_by_id(db, plan_id)
    if not plan:
        logger.warning("Cannot update billing plan: not found", extra={"plan_id": str(plan_id)})
        return None

    update_fields = payload.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(plan, field, value)

    await db.commit()
    await db.refresh(plan)
    logger.info("Billing plan updated", extra={"plan_id": str(plan.id), "updated_fields": list(update_fields.keys())})
    return plan

async def delete_billing_plan(db: AsyncSession, plan_id: UUID) -> bool:
    logger.info("Deleting billing plan", extra={"plan_id": str(plan_id)})
    plan = await get_billing_plan_by_id(db, plan_id)
    if not plan:
        logger.warning("Cannot delete billing plan: not found", extra={"plan_id": str(plan_id)})
        return False
    await db.delete(plan)
    await db.commit()
    logger.info("Billing plan deleted", extra={"plan_id": str(plan_id)})
    return True