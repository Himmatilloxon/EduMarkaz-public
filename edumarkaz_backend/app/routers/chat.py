import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from edumarkaz_backend.app.cruds import chat as crud_chat
from shared.app.cruds.utils.user_helpers import user_short_response
from shared.database import get_db
from shared.app.models.auth.users import User
from edumarkaz_backend.app.models.chat_models.chat import Chat
from edumarkaz_backend.app.schemas.chat_schemas.chat import ChatOut, ChatCreate, ChatPreview
from edumarkaz_backend.app.schemas.chat_schemas.message import MessageOut, MessageCreate
from shared.utils.security import get_current_user

router = APIRouter(prefix="/chats", tags=["Chats"])
logger = logging.getLogger(__name__)

@router.get("/previews", response_model=List[ChatPreview])
async def chat_previews(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"[PREVIEWS] Fetching chat previews for user {current_user.id}")
    previews = await crud_chat.get_chat_previews(db, current_user.id)
    logger.debug(f"[PREVIEWS] Raw DB results: {previews}")

    result = []
    for chat, last_msg, last_time, unread_count, interlocutor in previews:
        if interlocutor is None:
            logger.warning(f"[PREVIEWS] Interlocutor is None for chat {chat.id}")
            continue
        interlocutor_schema = await user_short_response(interlocutor, db)
        preview = ChatPreview(
            chat_id=chat.id,
            interlocutor=interlocutor_schema,
            last_message=last_msg,
            last_message_time=last_time,
            unread_count=unread_count or 0
        )
        logger.debug(f"[PREVIEWS] Processed preview: {preview}")
        result.append(preview)

    logger.info(f"[PREVIEWS] Returning {len(result)} chat previews for user {current_user.id}")
    return result if result else []


@router.post("/", response_model=ChatOut)
async def create_or_get_chat(chat_create: ChatCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info(f"[CREATE_CHAT] Request to create/get chat with peer {chat_create.peer_id} for user {current_user.id}")
    chat = await crud_chat.get_or_create_chat(db, current_user.id, chat_create.peer_id)
    logger.info(f"[CREATE_CHAT] Chat resolved: {chat.id}")
    return chat


@router.get("/", response_model=List[ChatOut])
async def list_my_chats(db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info(f"[LIST_CHATS] Fetching chats for user {current_user.id}")
    chats = await crud_chat.get_user_chats(db, current_user.id)
    logger.info(f"[LIST_CHATS] Found {len(chats)} chats for user {current_user.id}")
    return chats


@router.get("/{chat_id}/messages", response_model=List[MessageOut])
async def list_messages(
    chat_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    limit: int = Query(30, ge=1, le=100)
):
    logger.info(f"[MESSAGES] Fetching messages for chat {chat_id} by user {current_user.id}")

    chat = await db.execute(select(Chat).where(Chat.id == chat_id))
    chat = chat.scalars().first()
    if not chat:
        logger.warning(f"[MESSAGES] Chat {chat_id} not found")
        raise HTTPException(status_code=404, detail="Chat not found")

    if current_user.id not in [chat.user1_id, chat.user2_id]:
        logger.warning(f"[MESSAGES] Access denied for user {current_user.id} to chat {chat_id}")
        raise HTTPException(status_code=403, detail="Access denied")

    messages = await crud_chat.get_chat_messages(db, chat_id, limit=limit)
    logger.info(f"[MESSAGES] Returning {len(messages)} messages for chat {chat_id}")
    return messages


@router.post("/seen", status_code=200)
async def mark_seen(
    message_ids: List[UUID],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    await crud_chat.mark_messages_as_seen(db, message_ids=message_ids, user_id=current_user.id)


@router.post("/{chat_id}/messages", response_model=MessageOut)
async def send_message(chat_id: UUID, message_data: MessageCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info(f"[SEND] User {current_user.id} sending message to chat {chat_id}")
    chat = await db.execute(select(Chat).where(Chat.id == chat_id))
    chat = chat.scalars().first()

    if not chat:
        logger.warning(f"[SEND] Chat {chat_id} not found")
        raise HTTPException(status_code=404, detail="Chat not found")

    if chat.user1_id != current_user.id and chat.user2_id != current_user.id:
        logger.warning(f"[SEND] User {current_user.id} not authorized to post in chat {chat_id}")
        raise HTTPException(status_code=403, detail="Access denied")

    recipient_id = chat.user2_id if chat.user1_id == current_user.id else chat.user1_id

    message = await crud_chat.create_message(
        db=db,
        chat_id=chat_id,
        sender_id=current_user.id,
        recipient_id=UUID(str(recipient_id)),
        text=message_data.text
    )
    logger.info(f"[SEND] Message {message.id} sent to chat {chat_id}")
    return message


@router.delete("/{chat_id}")
async def delete_chat(chat_id: UUID, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    logger.info(f"[DELETE] User {current_user.id} requesting deletion of chat {chat_id}")
    chat = await db.execute(select(Chat).where(Chat.id == chat_id))
    chat = chat.scalars().first()

    if not chat:
        logger.warning(f"[DELETE] Chat {chat_id} not found")
        raise HTTPException(status_code=404, detail="Chat not found")

    if chat.user1_id != current_user.id and chat.user2_id != current_user.id:
        logger.warning(f"[DELETE] User {current_user.id} not allowed to delete chat {chat_id}")
        raise HTTPException(status_code=403, detail="You are not part of this chat")

    await crud_chat.delete_chat(db=db, chat_id=chat_id)
    logger.info(f"[DELETE] Chat {chat_id} deleted successfully")
    return {"message": "Chat deleted successfully"}