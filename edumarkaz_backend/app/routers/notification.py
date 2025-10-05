from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import List, Optional

from edumarkaz_backend.app.cruds.notification import notify_admins
from shared.database import get_db
from shared.enums import NotificationType, UserType
from shared.app.models.auth.users import User
from edumarkaz_backend.app.models.notification import Notification
from edumarkaz_backend.app.schemas.notification import NotificationRead, NotificationCreate, NotificationsResponse
from edumarkaz_backend.app.cruds import notification as cruds
from shared.utils.security import get_current_user

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/unread/count")
async def get_unread_notification_count(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    count = await cruds.count_unread_notifications(db, current_user.id)
    return {"count": count}

@router.post("/broadcast", response_model=list[NotificationRead])
async def broadcast_to_admins(
    payload: NotificationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.admin:
        raise HTTPException(403, "Only admins can broadcast notifications")

    return await notify_admins(db, payload)

@router.post("/", response_model=NotificationRead)
async def create_notification(
    notification_in: NotificationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
        Needs additional checking for sender
    :param notification_in:
    :param db:
    :param current_user:
    :return:
    """
    if current_user.id != notification_in.sender_id:
        raise HTTPException(403, "Not allowed")
    return await cruds.create_notification(db, notification_in)


@router.get("/older-than-latest", response_model=NotificationsResponse)
async def get_notifications_excluding_latest(
    already_has: int = 0,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(func.count()).select_from(Notification).filter_by(recipient_id=current_user.id)
    )
    total = result.scalar_one()
    notifications = await cruds.get_older_notifications(db, current_user.id, already_has)
    return {"notifications": notifications, "total": total}


@router.get("/", response_model=List[NotificationRead])
async def get_user_notifications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    notification_type: Optional[NotificationType] = None,
    unread_only: Optional[bool] = False
):
    return await cruds.get_user_notifications(db, current_user.id, notification_type, unread_only)


@router.get("/{notification_id}", response_model=NotificationRead)
async def get_notification_by_id(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    notif = await cruds.get_notification_by_id(db, notification_id, current_user.id)
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notif


@router.post("/{notification_id}/read", response_model=NotificationRead)
async def mark_notification_as_read(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    notif = await cruds.mark_notification_as_read(db, notification_id, current_user.id)
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notif


@router.delete("/{notification_id}")
async def delete_notification(
    notification_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    notif = await cruds.get_notification_by_id(db, notification_id, current_user.id)
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")

    success = await cruds.delete_notification(db, notification_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"message": "Notification deleted"}
