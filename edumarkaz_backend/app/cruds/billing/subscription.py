import logging
from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, and_

from shared.enums import SubscriptionPlan, CenterBillingMode, UserStatus
from edumarkaz_backend.app.models.billing_mods.subscription import Subscription
from edumarkaz_backend.app.models.billing_mods.subscription_payment import SubscriptionPayment
from edumarkaz_backend.app.models.education_center import EducationCenter
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.billing_mode.subscription import SubscriptionCreate
from edumarkaz_backend.app.schemas.billing_mode.subscription_payment import SubscriptionPaymentCreate

logger = logging.getLogger("billing.subscription")

PLAN_DURATIONS = {
    SubscriptionPlan.standard: timedelta(days=30),
    SubscriptionPlan.annual: timedelta(days=365),
    SubscriptionPlan.no_srm: timedelta(days=30),
}


async def create_subscription(db: AsyncSession, data: SubscriptionCreate, current_user: User) -> Subscription | None:
    logger.info("Creating subscription", extra={"center_id": str(data.center_id), "user_id": str(current_user.id)})

    result = await db.execute(select(EducationCenter).filter(EducationCenter.id == data.center_id))
    center = result.scalar_one_or_none()
    if not center or center.id != current_user.id:
        logger.warning("Center not found or unauthorized", extra={"center_id": str(data.center_id), "user_id": str(current_user.id)})
        raise HTTPException(status_code=404, detail="Education center not found or unauthorized")

    center.billing_mode = data.billing_mode
    await db.commit()
    logger.info("Center billing mode updated", extra={"center_id": str(center.id), "billing_mode": data.billing_mode.name})

    if data.billing_mode == CenterBillingMode.subscription:
        if not data.plan:
            logger.warning("Subscription plan missing for billing mode 'subscription'", extra={"center_id": str(center.id)})
            raise HTTPException(status_code=400, detail="Plan required for subscription billing")

        await db.execute(
            update(Subscription)
            .where(and_(
                Subscription.center_id == data.center_id,
                Subscription.is_current == True
            ))
            .values(is_current=False)
        )
        await db.commit()
        logger.info("Previous subscriptions expired", extra={"center_id": str(center.id)})

        now = datetime.now(timezone.utc)
        duration = timedelta(days=30) if data.is_trial else PLAN_DURATIONS.get(data.plan)
        if not duration:
            logger.error("Unsupported subscription plan", extra={"plan": data.plan})
            raise ValueError(f"Unsupported plan: {data.plan}")

        end_date = now + duration

        new_sub = Subscription(
            center_id=data.center_id,
            plan=data.plan,
            is_trial=data.is_trial,
            start_date=now,
            end_date=end_date,
            is_active=end_date > now,
            is_current=True,
        )
        db.add(new_sub)
        await db.commit()
        await db.refresh(new_sub)

        logger.info("New subscription created", extra={
            "subscription_id": str(new_sub.id),
            "center_id": str(new_sub.center_id),
            "plan": new_sub.plan.name,
            "is_trial": new_sub.is_trial,
            "end_date": str(new_sub.end_date)
        })

        return new_sub

    dummy_sub = Subscription(
        center_id=data.center_id,
        plan=None,
        is_trial=False,
        start_date=datetime.now(timezone.utc),
        end_date=datetime.now(timezone.utc),
        is_active=False,
        is_current=False,
    )
    logger.info("Dummy subscription returned for non-subscription billing", extra={"center_id": str(data.center_id)})
    return dummy_sub


async def get_subscription_by_center(db: AsyncSession, center_id: UUID):
    logger.info("Fetching current subscription by center", extra={"center_id": str(center_id)})
    result = await db.execute(
        select(Subscription).filter_by(center_id=center_id, is_current=True)
    )
    sub = result.scalar_one_or_none()
    if sub:
        logger.info("Current subscription found", extra={"subscription_id": str(sub.id)})
    else:
        logger.warning("No current subscription found", extra={"center_id": str(center_id)})
    return sub


async def get_subscription_by_id(db: AsyncSession, sub_id: UUID):
    logger.info("Fetching subscription by ID", extra={"subscription_id": str(sub_id)})
    result = await db.execute(select(Subscription).filter_by(id=sub_id))
    return result.scalar_one_or_none()


async def renew_subscription(db: AsyncSession, subscription: Subscription):
    logger.info("Renewing subscription", extra={"subscription_id": str(subscription.id)})
    duration = PLAN_DURATIONS.get(subscription.plan)
    if not duration:
        logger.error("Unsupported plan during renewal", extra={"plan": subscription.plan})
        raise ValueError(f"Unsupported plan: {subscription.plan}")

    now = datetime.now(timezone.utc)
    base_date = subscription.end_date if subscription.end_date and subscription.end_date > now else now
    subscription.end_date = base_date + duration
    await db.commit()
    await db.refresh(subscription)
    logger.info("Subscription renewed", extra={
        "subscription_id": str(subscription.id),
        "new_end_date": str(subscription.end_date)
    })
    return subscription


async def create_payment(db: AsyncSession, data: SubscriptionPaymentCreate):
    logger.info("Creating subscription payment", extra={"subscription_id": str(data.subscription_id), "amount": data.amount})
    new_payment = SubscriptionPayment(**data.model_dump())
    db.add(new_payment)
    await db.commit()
    await db.refresh(new_payment)
    logger.info("Subscription payment created", extra={"payment_id": str(new_payment.id)})
    return new_payment


async def get_user_payments(db: AsyncSession, user_id: UUID):
    logger.info("Fetching user subscription payments", extra={"user_id": str(user_id)})
    result = await db.execute(
        select(SubscriptionPayment)
        .join(Subscription)
        .filter(Subscription.center_id == user_id)
        .order_by(SubscriptionPayment.paid_at.desc())
    )
    payments = result.scalars().all()
    logger.info("Payments fetched", extra={"user_id": str(user_id), "count": len(payments)})
    return payments


async def check_and_deactivate_expired_subscriptions(db: AsyncSession):
    logger.info("Checking for expired subscriptions")
    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(Subscription).filter(
            Subscription.end_date != None,
            Subscription.end_date <= now,
            Subscription.is_active == True
        )
    )
    expired_subs = result.scalars().all()

    logger.info("Expired subscriptions found", extra={"count": len(expired_subs)})

    for sub in expired_subs:
        sub.is_active = False

        center_result = await db.execute(
            select(EducationCenter).filter_by(id=sub.center_id)
        )
        center = center_result.scalar_one_or_none()

        if center:
            user_result = await db.execute(
                select(User).filter_by(id=center.id)
            )
            user = user_result.scalar_one_or_none()

            if user:
                user.user_status = UserStatus.inactive
                logger.warning("User deactivated due to expired subscription", extra={"user_id": str(user.id)})

    await db.commit()
    logger.info("Expired subscriptions deactivated")
