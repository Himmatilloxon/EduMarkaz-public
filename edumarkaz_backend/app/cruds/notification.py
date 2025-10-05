from uuid import UUID
from typing import Optional, Sequence

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from shared.enums import NotificationType, UserType, NotificationAudience
from edumarkaz_backend.app.models.notification import Notification
from shared.app.models.auth.users import User
from edumarkaz_backend.app.schemas.notification import NotificationCreate
from shared.utils.notification_message import get_notification_message


async def create_notification(db: AsyncSession, notification_in: NotificationCreate) -> Notification:
    notif = Notification(**notification_in.model_dump())
    db.add(notif)
    await db.commit()
    await db.refresh(notif)
    return await get_notification_by_id(db, notif.id, notif.recipient_id)


async def notify_admins(db: AsyncSession, notification_in: NotificationCreate):
    result = await db.execute(select(User).where(User.user_type == UserType.admin))
    admins = result.scalars().all()

    notifications = []
    for admin in admins:
        notif = Notification(
            recipient_id=admin.id,
            sender_id=notification_in.sender_id,
            notification_type=notification_in.notification_type,
            audience=NotificationAudience.admin,
            data=notification_in.data,
            message=get_notification_message(notification_in.notification_type, notification_in.data),
        )
        notifications.append(notif)

    db.add_all(notifications)
    await db.commit()
    return notifications


async def get_user_notifications(
    db: AsyncSession,
    user_id: UUID,
    notification_type: Optional[NotificationType] = None,
    unread_only: bool = False
) -> Sequence[Notification]:
    stmt = select(Notification).options(
        selectinload(Notification.sender),
        selectinload(Notification.recipient)
    ).where(Notification.recipient_id == user_id)

    if notification_type:
        stmt = stmt.where(Notification.notification_type == notification_type)
    if unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))

    stmt = stmt.order_by(Notification.created_at.desc())
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_notification_by_id(db: AsyncSession, notification_id: UUID, user_id: UUID) -> Optional[Notification]:
    stmt = select(Notification).options(
        selectinload(Notification.sender),
        selectinload(Notification.recipient)
    ).where(
        Notification.id == notification_id,
        Notification.recipient_id == user_id
    )
    result = await db.execute(stmt)
    return result.scalars().first()


async def mark_notification_as_read(db: AsyncSession, notification_id: UUID, user_id: UUID) -> Optional[Notification]:
    notif = await get_notification_by_id(db, notification_id, user_id)
    if not notif:
        return None
    notif.is_read = True
    await db.commit()
    await db.refresh(notif)
    return notif


async def delete_notification(db: AsyncSession, notification_id: UUID, user_id: UUID) -> bool:
    notif = await get_notification_by_id(db, notification_id, user_id)
    if not notif:
        return False
    await db.delete(notif)
    await db.commit()
    return True


async def get_older_notifications(db: AsyncSession, user_id: UUID, skip_latest: int) -> Sequence[Notification]:
    stmt = (
        select(Notification)
        .options(
            selectinload(Notification.sender),
            selectinload(Notification.recipient)
        )
        .where(Notification.recipient_id == user_id)
        .order_by(Notification.created_at.desc())
        .offset(skip_latest)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def count_unread_notifications(db: AsyncSession, user_id: UUID) -> int:
    stmt = select(func.count()).where(
        Notification.recipient_id == user_id,
        Notification.is_read.is_(False)
    )
    result = await db.execute(stmt)
    return result.scalar_one()
