import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from edumarkaz_backend.app.cruds.notification import notify_admins
from shared.enums import PaymentStatus, NotificationType
from edumarkaz_backend.app.models.billing_mods.payment_application import PaymentApplication
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.billing_mode.payment_application import PaymentApplicationCreate
from edumarkaz_backend.app.schemas.notification import NotificationCreate

logger = logging.getLogger("billing.payment")

async def create_payment_application(db: AsyncSession, applicant_id: UUID, data: PaymentApplicationCreate):
    logger.info("Creating payment application", extra={
        "applicant_id": str(applicant_id),
        "plan": data.plan,
        "amount_paid": data.amount_paid
    })

    payment = PaymentApplication(
        applicant_id=applicant_id,
        plan=data.plan,
        amount_paid=data.amount_paid,
        path=data.path,
        status=PaymentStatus.pending
    )
    db.add(payment)
    await db.commit()
    await db.refresh(payment)

    logger.info("Payment application created", extra={"application_id": str(payment.id)})

    notif = NotificationCreate(
        sender_id=applicant_id,
        notification_type=NotificationType.system_alert,
        data={"application_id": str(payment.id)},
    )
    await notify_admins(db, notif)
    logger.info("Admins notified about new payment application", extra={"application_id": str(payment.id)})

    return payment


async def get_payment_application_by_id(db: AsyncSession, app_id: UUID):
    logger.info("Fetching payment application by ID", extra={"application_id": str(app_id)})
    result = await db.execute(
        select(PaymentApplication).where(PaymentApplication.id == app_id)
    )
    app = result.scalar_one_or_none()
    if app:
        logger.info("Payment application found", extra={"application_id": str(app.id)})
    else:
        logger.warning("Payment application not found", extra={"application_id": str(app_id)})
    return app


async def get_all_applications(
    db: AsyncSession,
    search: Optional[str] = None,
    sort_order: str = "asc",
    status: Optional[PaymentStatus] = None,
    skip: int = 0,
    limit: int = 20
) -> list[PaymentApplication]:
    logger.info("Fetching all payment applications", extra={
        "search": search,
        "sort_order": sort_order,
        "status": status.name if status else None,
        "skip": skip,
        "limit": limit
    })

    stmt = select(PaymentApplication).join(PaymentApplication.applicant)

    if search:
        stmt = stmt.where(
            or_(
                User.username.ilike(f"%{search}%"),
                User.phone_number.ilike(f"%{search}%")
            )
        )

    if status:
        stmt = stmt.where(PaymentApplication.status == status)

    if sort_order == "asc":
        stmt = stmt.order_by(PaymentApplication.created_at.asc())
    else:
        stmt = stmt.order_by(PaymentApplication.created_at.desc())

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    apps = result.scalars().all()

    logger.info("Fetched payment applications", extra={"count": len(apps)})
    return apps


async def get_applications_by_applicant(db: AsyncSession, applicant_id: UUID):
    logger.info("Fetching applications by applicant", extra={"applicant_id": str(applicant_id)})
    result = await db.execute(
        select(PaymentApplication).where(PaymentApplication.applicant_id == applicant_id)
    )
    apps = result.scalars().all()
    logger.info("Fetched applications by applicant", extra={"count": len(apps), "applicant_id": str(applicant_id)})
    return apps


async def update_payment_status(db: AsyncSession, app_id: UUID, new_status: PaymentStatus):
    logger.info("Updating payment application status", extra={
        "application_id": str(app_id),
        "new_status": new_status.name
    })
    app = await get_payment_application_by_id(db, app_id)
    if not app:
        logger.warning("Cannot update status: application not found", extra={"application_id": str(app_id)})
        return None
    app.status = new_status
    await db.commit()
    await db.refresh(app)
    logger.info("Payment application status updated", extra={
        "application_id": str(app.id),
        "status": app.status
    })
    return app


async def delete_payment_application(db: AsyncSession, app_id: UUID):
    logger.info("Deleting payment application", extra={"application_id": str(app_id)})
    app = await get_payment_application_by_id(db, app_id)
    if not app:
        logger.warning("Cannot delete: application not found", extra={"application_id": str(app_id)})
        return False
    await db.delete(app)
    await db.commit()
    logger.info("Payment application deleted", extra={"application_id": str(app_id)})
    return True
