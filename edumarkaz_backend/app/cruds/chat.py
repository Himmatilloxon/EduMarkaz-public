import logging
from typing import List

from sqlalchemy import func, and_, or_, case, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload
from uuid import UUID

from shared.app.cruds.utils.user_helpers import user_short_response
from shared.app.models.auth.users import User
from edumarkaz_backend.app.models.chat_models.chat import Chat
from edumarkaz_backend.app.models.chat_models.message import Message
from edumarkaz_backend.app.schemas.chat_schemas.chat import ChatUserStatus, ChatPreview
from shared.app.schemas.auth.users import UserOutwithImage

from shared.websocket.ws_manager import manager

logger = logging.getLogger(__name__)

async def get_or_create_chat(db: AsyncSession, user1_id: UUID, user2_id: UUID) -> Chat:
    logger.info(f"Checking for existing chat between {user1_id} and {user2_id}")
    result = await db.execute(
        select(Chat).where(
            ((Chat.user1_id == user1_id) & (Chat.user2_id == user2_id)) |
            ((Chat.user1_id == user2_id) & (Chat.user2_id == user1_id))
        )
    )
    chat = result.scalars().first()

    if not chat:
        logger.info(f"No existing chat found. Creating new chat between {user1_id} and {user2_id}")
        chat = Chat(user1_id=user1_id, user2_id=user2_id)
        db.add(chat)
        await db.commit()
        await db.refresh(chat)
    else:
        logger.info(f"Found existing chat {chat.id} between users")

    return chat


async def create_message(db: AsyncSession, chat_id: UUID, sender_id: UUID, recipient_id: UUID, text: str) -> Message:
    logger.info(f"Creating message from {sender_id} to {recipient_id} in chat {chat_id}")
    message = Message(
        chat_id=chat_id,
        sender_id=sender_id,
        recipient_id=recipient_id,
        text=text,
        is_read=False
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)
    logger.info(f"Message {message.id} created successfully")
    return message


async def get_chat_messages(db: AsyncSession, chat_id: UUID, limit: int = 30):
    logger.info(f"Fetching up to {limit} messages for chat {chat_id}")
    result = await db.execute(
        select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at.desc()).limit(limit)
    )
    return result.scalars().all()


async def mark_all_messages_as_seen(db: AsyncSession, chat_id: UUID, user_id: UUID):
    logger.info(f"Marking all messages as seen in chat {chat_id} for user {user_id}")
    await db.execute(
        update(Message)
        .where(Message.chat_id == chat_id, Message.sender_id != user_id, Message.is_read == False)
        .values(is_read=True)
    )
    await db.commit()
    logger.info(f"All unseen messages marked as read for user {user_id} in chat {chat_id}")


async def mark_messages_as_seen(db: AsyncSession, message_ids: List[UUID], user_id: UUID):
    if not message_ids:
        logger.warning("No message IDs provided for marking as seen.")
        return

    logger.info(f"Marking messages {message_ids} as seen for user {user_id}")
    await db.execute(
        update(Message)
        .where(Message.id.in_(message_ids), Message.recipient_id == user_id, Message.is_read == False)
        .values(is_read=True)
    )
    await db.commit()
    logger.info(f"Marked {len(message_ids)} messages as read for user {user_id}")


async def mark_message_as_seen(db: AsyncSession, message_id: UUID, user_id: UUID):
    logger.info(f"Attempting to mark message {message_id} as seen for user {user_id}")
    result = await db.execute(
        select(Message).where(
            Message.id == message_id,
            Message.recipient_id == user_id,
            Message.is_read == False
        )
    )
    message = result.scalars().first()

    if not message:
        logger.warning(f"[DB:SEEN] No message found for ID={message_id}, recipient={user_id}")
        return

    message.is_read = True
    await db.commit()
    logger.info(f"[DB:SEEN] Message {message_id} marked as seen by {user_id}")


async def get_user_chats(db: AsyncSession, user_id: UUID):
    logger.info(f"Fetching all chats for user {user_id}")
    result = await db.execute(
        select(Chat).options(joinedload(Chat.messages)).where(
            (Chat.user1_id == user_id) | (Chat.user2_id == user_id)
        ).order_by(Chat.created_at.desc())
    )
    return result.scalars().all()


async def get_chat_previews(db: AsyncSession, current_user_id: UUID):
    logger.info(f"Fetching chat previews for user {current_user_id}")
    sub_last_msg = (
        select(
            Message.chat_id.label("chat_id"),
            func.max(Message.created_at).label("last_time")
        )
        .group_by(Message.chat_id)
        .subquery()
    )

    sub_unread = (
        select(
            Message.chat_id.label("chat_id"),
            func.count(Message.id).label("unread_count")
        )
        .where(
            Message.recipient_id == current_user_id,
            Message.is_read == False
        )
        .group_by(Message.chat_id)
        .subquery()
    )

    interlocutor_id = case(
        (Chat.user1_id == current_user_id, Chat.user2_id),
        else_=Chat.user1_id
    ).label("interlocutor_id")

    query = (
        select(
            Chat,
            Message.text.label("last_message"),
            Message.created_at.label("last_message_time"),
            func.coalesce(sub_unread.c.unread_count, 0).label("unread_count"),
            User
        )
        .join(Message, Message.chat_id == Chat.id)
        .join(sub_last_msg, and_(
            sub_last_msg.c.chat_id == Message.chat_id,
            sub_last_msg.c.last_time == Message.created_at
        ))
        .outerjoin(sub_unread, sub_unread.c.chat_id == Chat.id)
        .join(User, User.id == interlocutor_id)
        .where(or_(Chat.user1_id == current_user_id, Chat.user2_id == current_user_id))
        .order_by(Message.created_at.desc())
    )

    result = await db.execute(query)
    return result.all()


async def delete_chat(db: AsyncSession, chat_id: UUID):
    logger.info(f"Deleting chat {chat_id}")
    result = await db.execute(select(Chat).where(Chat.id == chat_id))
    chat = result.scalars().first()
    if chat:
        await db.delete(chat)
        await db.commit()
        logger.info(f"Chat {chat_id} deleted successfully")
    else:
        logger.warning(f"Attempted to delete non-existent chat {chat_id}")
    return {"detail": "Chat deleted"}


async def build_chat_preview_for_user(db: AsyncSession, chat_id: UUID, user_id: UUID) -> ChatPreview:
    logger.info(f"Building chat preview for user {user_id} in chat {chat_id}")
    result = await db.execute(select(Chat).options(selectinload(Chat.user1), selectinload(Chat.user2)).where(Chat.id == chat_id))
    chat = result.scalars().first()
    if not chat:
        logger.error(f"Chat {chat_id} not found for user {user_id}")
        raise ValueError("Chat not found")

    interlocutor = chat.user1 if chat.user2_id == user_id else chat.user2
    interlocutor_schema = await user_short_response(interlocutor, db)

    result = await db.execute(
        select(Message).where(Message.chat_id == chat_id).order_by(Message.created_at.desc()).limit(1)
    )
    last_msg = result.scalars().first()

    result = await db.execute(
        select(func.count(Message.id)).where(
            Message.chat_id == chat_id,
            Message.recipient_id == user_id,
            Message.is_read == False
        )
    )
    unread_count = result.scalar()

    logger.info(f"Chat preview built for chat {chat_id} and user {user_id}")
    return ChatPreview(
        chat_id=UUID(str(chat.id)),
        interlocutor=interlocutor_schema,
        last_message=last_msg.text if last_msg else "",
        last_message_time=last_msg.created_at if last_msg else None,
        unread_count=unread_count
    )


async def get_chat_partners(db: AsyncSession, user_id: UUID) -> List[UUID]:
    logger.info(f"Getting chat partners for user {user_id}")
    result = await db.execute(
        select(Chat).where((Chat.user1_id == user_id) | (Chat.user2_id == user_id))
    )
    chats = result.scalars().all()
    partner_ids = [chat.user2_id if chat.user1_id == user_id else chat.user1_id for chat in chats]
    logger.info(f"Found {len(partner_ids)} chat partners for user {user_id}")
    return partner_ids


def user_status_response(user: UserOutwithImage) -> ChatUserStatus:
    logger.info(f"Getting online status for user {user.id}")
    return ChatUserStatus(
        user=user,
        is_online=manager.is_online(user.id),
    )