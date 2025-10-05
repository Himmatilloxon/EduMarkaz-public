import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.billing_mode.subscription import SubscriptionCreate, SubscriptionOut
from edumarkaz_backend.app.cruds.billing import subscription as crud_subscription
from edumarkaz_backend.app.schemas.billing_mode.subscription_payment import SubscriptionPaymentOut, SubscriptionPaymentCreate
from shared.utils.security import get_current_user

router = APIRouter(prefix="/subscriptions", tags=["Subscription"])
logger = logging.getLogger(__name__)

# ------------------------
# 🔹 SUBSCRIPTION ROUTES
# ------------------------

@router.post("/create", response_model=SubscriptionOut)
async def create_new_subscription(
    data: SubscriptionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"📦 User {current_user.id} creating subscription for center {data.center_id}")
    subscription = await crud_subscription.create_subscription(db, data, current_user)
    logger.info(f"✅ Subscription created (id={subscription.id}) by user {current_user.id}")
    return subscription


@router.get("/center/{center_id}", response_model=SubscriptionOut)
async def get_subscription(center_id: UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"📦 Fetching subscription for center {center_id}")
    subscription = await crud_subscription.get_subscription_by_center(db, center_id)
    if not subscription:
        logger.warning(f"❌ Subscription not found for center {center_id}")
        raise HTTPException(status_code=404, detail="Subscription not found")
    logger.info(f"✅ Subscription found: {subscription.id} for center {center_id}")
    return subscription


@router.patch("/renew/{subscription_id}", response_model=SubscriptionOut)
async def renew_subscription(
    subscription_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"🔁 User {current_user.id} requests renewal for subscription {subscription_id}")
    subscription = await crud_subscription.get_subscription_by_id(db, subscription_id)
    if not subscription:
        logger.warning(f"❌ Subscription {subscription_id} not found for renewal")
        raise HTTPException(status_code=404, detail="Subscription not found")

    if subscription.center_id != current_user.id:
        logger.warning(f"⛔ User {current_user.id} unauthorized to renew subscription {subscription_id}")
        raise HTTPException(status_code=403, detail="Unauthorized")

    subscription = await crud_subscription.renew_subscription(db, subscription)
    logger.info(f"✅ Subscription {subscription.id} renewed by user {current_user.id}")
    return subscription


# ------------------------
# 💳 PAYMENT ROUTES
# ------------------------

@router.post("/payments", response_model=SubscriptionPaymentOut)
async def register_payment(
    data: SubscriptionPaymentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"💳 User {current_user.id} registering payment for subscription {data.subscription_id}")
    payment = await crud_subscription.create_payment(db, data)
    logger.info(f"✅ Payment recorded (id={payment.id}) by user {current_user.id}")
    return payment


@router.get("/payments", response_model=List[SubscriptionPaymentOut])
async def list_payments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"📄 Listing payments for user {current_user.id}")
    return await crud_subscription.get_user_payments(db, current_user.id)
